"""
Speech-to-Text API Router
"""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, Request
from fastapi.responses import JSONResponse

from ...core.limiter import limiter

from ...services.stt_service import get_stt_service, STTService
from ...services.file_service import get_file_service, FileService
from ...schemas.stt import (
    TranscriptionResponse,
    TranscriptionRequest,
    LanguageInfo,
    LanguageListResponse,
)
from ...core.config import get_settings
from sqlalchemy.orm import Session
from app.models import get_db, AudioFile, Transcript
from ...workers.tasks import process_audio_file
from celery.result import AsyncResult
from ...schemas.stt import (
    TranscriptionResponse,
    TranscriptionRequest,
    LanguageInfo,
    LanguageListResponse,
    AsyncTranscriptionResponse,
    TaskStatusResponse,
)


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/stt", tags=["Speech-to-Text"])
settings = get_settings()


@router.get("/languages", response_model=LanguageListResponse)
async def get_supported_languages(
    stt_service: STTService = Depends(get_stt_service),
):
    """
    Get list of supported languages for speech-to-text
    """
    languages = stt_service.get_supported_languages()
    return LanguageListResponse(
        languages=languages,
        total=len(languages),
    )


@router.post("/upload", response_model=TranscriptionResponse)
@limiter.limit("10/minute")
async def transcribe_upload(
    request: Request,
    file: UploadFile = File(..., description="Audio file to transcribe"),
    language: str = Form(default="en-US", description="Language code"),
    enable_punctuation: bool = Form(default=True, description="Enable automatic punctuation"),
    enable_word_timestamps: bool = Form(default=True, description="Include word-level timestamps"),
    enable_diarization: bool = Form(default=False, description="Enable speaker diarization"),
    speaker_count: Optional[int] = Form(default=None, description="Expected number of speakers"),
    prompt: Optional[str] = Form(None, description="Custom vocabulary/keywords (e.g. 'VoiceForge, PyTorch')"),
    stt_service: STTService = Depends(get_stt_service),
    file_service: FileService = Depends(get_file_service),
    db: Session = Depends(get_db),

):
    """
    Transcribe an uploaded audio file
    
    Supports: WAV, MP3, M4A, FLAC, OGG, WebM
    
    For files longer than 1 minute, consider using the async endpoint.
    """
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    ext = file.filename.split(".")[-1].lower()
    if ext not in settings.supported_audio_formats_list:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format: {ext}. Supported: {', '.join(settings.supported_audio_formats_list)}"
        )
    
    # Validate language
    if language not in settings.supported_languages_list:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language: {language}. Supported: {', '.join(settings.supported_languages_list)}"
        )
    
    try:
        # Read file content
        content = await file.read()
        
        # Save to storage
        storage_path, metadata = file_service.save_upload(
            file_content=content,
            original_filename=file.filename,
        )
        
        logger.info(f"Processing transcription for {file.filename} ({len(content)} bytes)")
        
        # Perform transcription
        result = stt_service.transcribe_file(
            audio_path=storage_path,
            language=language,
            enable_automatic_punctuation=enable_punctuation,
            enable_word_time_offsets=enable_word_timestamps,
            enable_speaker_diarization=enable_diarization,
            diarization_speaker_count=speaker_count,
            sample_rate=metadata.get("sample_rate"),
            prompt=prompt, # Custom vocabulary
        )
        
        # Clean up temp file (optional - could keep for history)
        # file_service.delete_file(storage_path)
        
        # Save to database

        try:
            # 1. Create AudioFile record
            audio_file = AudioFile(
                storage_path=str(storage_path),
                original_filename=file.filename,
                duration=result.duration,
                format=ext,
                sample_rate=metadata.get("sample_rate"),
                language=language,
                detected_language=result.language,
                status="done"
            )
            db.add(audio_file)
            db.flush() # get ID
            
            # 2. Create Transcript record
            transcript = Transcript(
                audio_file_id=audio_file.id,
                raw_text=result.text,
                processed_text=result.text, # initially same
                segments=[s.model_dump() for s in result.segments] if result.segments else [],
                language=result.language,
                created_at=datetime.utcnow(),
            )
            db.add(transcript)
            db.commit()
            db.refresh(transcript)
            
            # Return result with ID
            response_data = result.model_dump()
            response_data["id"] = transcript.id
            
            # Explicitly validate to catch errors early
            try:
                return TranscriptionResponse(**response_data)
            except Exception as e:
                logger.error(f"Validation error for response: {e}")
                logger.error(f"Response data: {response_data}")
                raise HTTPException(status_code=500, detail=f"Response validation failed: {str(e)}")
            # return response - removed undefined variable
            
        except Exception as e:
            logger.error(f"Failed to save to DB: {e}")
            # Don't fail the request if DB save fails, just return result
            # But in production we might want to ensure persistence
            return result
        
    except FileNotFoundError as e:
        logger.error(f"File error: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Transcription failed: {e}")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")


@router.post("/upload/quality")
async def transcribe_quality(
    file: UploadFile = File(..., description="Audio file to transcribe"),
    language: str = Form(default="en-US", description="Language code"),
    preprocess: bool = Form(default=False, description="Apply noise reduction (5-15% WER improvement)"),
    prompt: Optional[str] = Form(None, description="Custom vocabulary/keywords"),
):
    """
    High-quality transcription mode (optimized for accuracy).
    
    Features:
    - beam_size=5 for more accurate decoding (~40% fewer errors)
    - condition_on_previous_text=False to reduce hallucinations
    - Optional audio preprocessing for noisy environments
    
    Trade-off: ~2x slower than standard mode
    Best for: Important recordings, noisy audio, reduced error tolerance
    """
    from app.services.whisper_stt_service import get_whisper_stt_service
    import tempfile
    import os
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    try:
        content = await file.read()
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(content)
            temp_path = f.name
        
        try:
            stt_service = get_whisper_stt_service()
            result = stt_service.transcribe_quality(
                temp_path,
                language=language,
                preprocess=preprocess,
                prompt=prompt,
            )
            return result
        finally:
            try:
                os.unlink(temp_path)
            except:
                pass
                
    except Exception as e:
        logger.exception(f"Quality transcription failed: {e}")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")


@router.post("/upload/batch")
async def transcribe_batch(
    files: List[UploadFile] = File(..., description="Multiple audio files to transcribe"),
    language: str = Form(default="en-US", description="Language code"),
    batch_size: int = Form(default=8, description="Batch size (8 optimal for CPU)"),
):
    """
    Batch transcription for high throughput.
    
    Uses BatchedInferencePipeline for 2-3x speedup on concurrent files.
    
    Best for: Processing multiple files, API with high concurrency
    """
    from app.services.whisper_stt_service import get_whisper_stt_service
    import tempfile
    import os
    
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    results = []
    stt_service = get_whisper_stt_service()
    
    for file in files:
        if not file.filename:
            continue
            
        try:
            content = await file.read()
            
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                f.write(content)
                temp_path = f.name
            
            try:
                result = stt_service.transcribe_batched(
                    temp_path,
                    language=language,
                    batch_size=batch_size,
                )
                result["filename"] = file.filename
                results.append(result)
            finally:
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except Exception as e:
            logger.error(f"Failed to transcribe {file.filename}: {e}")
            results.append({
                "filename": file.filename,
                "error": str(e),
            })
    
    return {
        "count": len(results),
        "results": results,
        "mode": "batched",
        "batch_size": batch_size,
    }


@router.post("/async-upload", response_model=AsyncTranscriptionResponse)
async def transcribe_async_upload(
    file: UploadFile = File(..., description="Audio file to transcribe"),
    language: str = Form(default="en-US", description="Language code"),
    file_service: FileService = Depends(get_file_service),
    db: Session = Depends(get_db),
):
    """
    Asynchronously transcribe an uploaded audio file (Celery)
    """
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    ext = file.filename.split(".")[-1].lower()
    if ext not in settings.supported_audio_formats_list:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format: {ext}"
        )
        
    try:
        content = await file.read()
        storage_path, metadata = file_service.save_upload(
            file_content=content,
            original_filename=file.filename,
        )
        
        # Create AudioFile record with 'queued' status
        audio_file = AudioFile(
            storage_path=str(storage_path),
            original_filename=file.filename,
            duration=0.0, # Will be updated by worker
            format=ext,
            sample_rate=metadata.get("sample_rate"),
            language=language,
            status="queued"
        )
        db.add(audio_file)
        db.commit()
        db.refresh(audio_file)
        
        # Trigger Celery Task
        task = process_audio_file.delay(audio_file.id)
        
        return AsyncTranscriptionResponse(
            task_id=task.id,
            audio_file_id=audio_file.id,
            status="queued",
            message="File uploaded and queued for processing"
        )
        
    except Exception as e:
        logger.exception(f"Async upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str, db: Session = Depends(get_db)):
    """
    Check status of an async transcription task
    """
    task_result = AsyncResult(task_id)
    
    response = TaskStatusResponse(
        task_id=task_id,
        status=task_result.status.lower(),
        created_at=datetime.utcnow(), # Approximate or fetch from DB tracked tasks
        updated_at=datetime.utcnow()
    )
    
    if task_result.successful():
        # If successful, the result of the task function isn't returned directly 
        # because process_audio_file returns None (it saves to DB).
        # We need to find the Transcript associated with this task if possible.
        # Ideally, we should store task_id in AudioFile or Transcript to link them.
        # For now, we just report completion.
        response.status = "completed"
        response.progress = 100.0
    elif task_result.failed():
        response.status = "failed"
        response.error = str(task_result.result)
    elif task_result.state == 'PROGRESS':
        response.status = "processing"
        # If we had progress updating in the task, we could read it here
    
    return response


@router.post("/transcribe-bytes", response_model=TranscriptionResponse)
async def transcribe_bytes(
    audio_content: bytes,
    language: str = "en-US",
    encoding: str = "LINEAR16",
    sample_rate: int = 16000,
    stt_service: STTService = Depends(get_stt_service),
):
    """
    Transcribe raw audio bytes (for streaming/real-time use)
    
    This endpoint is primarily for internal use or advanced clients
    that send pre-processed audio data.
    """
    try:
        result = stt_service.transcribe_bytes(
            audio_content=audio_content,
            language=language,
            encoding=encoding,
            sample_rate=sample_rate,
        )
        return result
    except Exception as e:
        logger.exception(f"Transcription failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# TODO: WebSocket endpoint for real-time streaming
# @router.websocket("/stream")
# async def stream_transcription(websocket: WebSocket):
#     """Real-time streaming transcription via WebSocket"""
#     pass

@router.post("/upload/diarize")
async def diarize_audio(
    file: UploadFile = File(..., description="Audio file to diarize"),
    num_speakers: Optional[int] = Form(None, description="Exact number of speakers (optional)"),
    min_speakers: Optional[int] = Form(None, description="Minimum number of speakers (optional)"),
    max_speakers: Optional[int] = Form(None, description="Maximum number of speakers (optional)"),
    language: Optional[str] = Form(None, description="Language code (e.g., 'en'). Auto-detected if not provided."),
    preprocess: bool = Form(False, description="Apply noise reduction before processing (improves accuracy for noisy audio)"),
):
    """
    Perform Speaker Diarization ("Who said what").
    
    Uses faster-whisper for transcription + pyannote.audio for speaker identification.
    
    Requires:
    - HF_TOKEN in .env for Pyannote model access
    
    Returns:
    - segments: List of segments with timestamps, text, and speaker labels
    - speaker_stats: Speaking time per speaker
    - language: Detected/specified language
    """
    from app.services.diarization_service import get_diarization_service
    import tempfile
    import os
    
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
        
    try:
        # Save temp file
        content = await file.read()
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(content)
            temp_path = f.name
            
        try:
            service = get_diarization_service()
            result = service.process_audio(
                temp_path,
                num_speakers=num_speakers,
                min_speakers=min_speakers,
                max_speakers=max_speakers,
                language=language,
                preprocess=preprocess,
            )
            return result
            
        except ValueError as e:
            # Token missing
            raise HTTPException(status_code=400, detail=str(e))
        except ImportError as e:
            # Not installed
            raise HTTPException(status_code=503, detail=str(e))
        except Exception as e:
            logger.exception("Diarization error")
            raise HTTPException(status_code=500, detail=f"Diarization failed: {str(e)}")
            
        finally:
            try:
                os.unlink(temp_path)
            except:
                pass
                
    except Exception as e:
        logger.error(f"Diarization request failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
