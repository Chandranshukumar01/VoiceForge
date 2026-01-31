"""
Transcript Management Routes
CRUD operations and Export
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Response, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from datetime import datetime

from ...models import get_db, Transcript, AudioFile
from ...schemas.transcript import TranscriptResponse, TranscriptUpdate
from ...services.nlp_service import get_nlp_service, NLPService
from ...services.export_service import ExportService


router = APIRouter(prefix="/transcripts", tags=["Transcripts"])


@router.get("", response_model=List[TranscriptResponse])
async def list_transcripts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all transcripts"""
    transcripts = db.query(Transcript).order_by(Transcript.created_at.desc()).offset(skip).limit(limit).all()
    return transcripts


@router.get("/{transcript_id}", response_model=TranscriptResponse)
async def get_transcript(
    transcript_id: int,
    db: Session = Depends(get_db),
):
    """Get specific transcript details"""
    transcript = db.query(Transcript).filter(Transcript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    return transcript


@router.post("/{transcript_id}/analyze")
async def analyze_transcript(
    transcript_id: int,
    db: Session = Depends(get_db),
    nlp_service: NLPService = Depends(get_nlp_service),
):
    """Run NLP analysis on a transcript"""
    transcript = db.query(Transcript).filter(Transcript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    if not transcript.processed_text:
        raise HTTPException(status_code=400, detail="Transcript has no text content")
        
    # Run analysis
    analysis = nlp_service.process_transcript(transcript.processed_text)
    
    # Update DB
    transcript.sentiment = analysis["sentiment"]
    transcript.topics = {"keywords": analysis["keywords"]}
    transcript.summary = analysis["summary"]
    transcript.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(transcript)
    
    return {
        "status": "success",
        "analysis": analysis
    }


@router.get("/{transcript_id}/export")
async def export_transcript(
    transcript_id: int,
    format: str = Query(..., regex="^(txt|srt|vtt|pdf)$"),
    db: Session = Depends(get_db),
):
    """
    Export transcript to specific format
    """
    transcript = db.query(Transcript).filter(Transcript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    # Convert model to dict for service
    data = {
        "id": transcript.id,
        "text": transcript.processed_text,
        "created_at": str(transcript.created_at),
        "duration": 0,
        "segments": transcript.segments,
        "words": [],
        "sentiment": transcript.sentiment,
    }
    
    if format == "txt":
        content = ExportService.to_txt(data)
        media_type = "text/plain"
    elif format == "srt":
        content = ExportService.to_srt(data)
        media_type = "text/plain"
    elif format == "vtt":
        content = ExportService.to_vtt(data)
        media_type = "text/vtt"
    elif format == "pdf":
        content = ExportService.to_pdf(data)
        media_type = "application/pdf"
    else:
        raise HTTPException(status_code=400, detail="Unsupported format")
        
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="transcript_{transcript_id}.{format}"'
        }
    )
@router.post("/meeting")
async def process_meeting(
    file: UploadFile = File(..., description="Audio recording of meeting"),
    num_speakers: Optional[int] = Form(None, description="Number of speakers (hint)"),
    language: Optional[str] = Form(None, description="Language code"),
    db: Session = Depends(get_db),
):
    """
    Process a meeting recording:
    1. Diarization (Who spoke when)
    2. Transcription (What was said)
    3. NLP Analysis (Summary, Action Items, Sentiment)
    4. Save to DB
    """
    import shutil
    import os
    import tempfile
    from ...services.meeting_service import get_meeting_service
    
    # Save upload to temp file
    suffix = os.path.splitext(file.filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
        
    try:
        meeting_service = get_meeting_service()
        
        # Run full pipeline
        # This can be slow (minutes) so strictly speaking should be a background task
        # But for this MVP level we'll do it synchronously with a long timeout
        result = meeting_service.process_meeting(
            audio_path=tmp_path,
            num_speakers=num_speakers, 
            language=language
        )
        
        # Save to DB
        # Create AudioFile record first
        audio_file = AudioFile(
            filename=file.filename,
            filepath="processed_in_memory", # We delete temp file, so no perm path
            duration=result["metadata"]["duration_seconds"],
            file_size=0,
            format=suffix.replace(".", "")
        )
        db.add(audio_file)
        db.commit()
        db.refresh(audio_file)
        
        # Create Transcript record
        transcript = Transcript(
            audio_file_id=audio_file.id,
            raw_text=result["raw_text"],
            processed_text=result["raw_text"],
            segments=result["transcript_segments"],
            sentiment=result["sentiment"],
            topics={"keywords": result["topics"]},
            action_items=result["action_items"],
            attendees=result["metadata"]["attendees"],
            summary=result["summary"],
            language=result["metadata"]["language"],
            confidence=0.95, # Estimated
            duration=result["metadata"]["duration_seconds"],
            created_at=datetime.utcnow()
        )
        db.add(transcript)
        db.commit()
        db.refresh(transcript)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup
        try:
            os.unlink(tmp_path)
        except:
            pass
