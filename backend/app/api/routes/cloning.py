"""
Voice Cloning API Routes
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import FileResponse
from typing import List, Optional
import os
import shutil
import tempfile
import uuid

from app.services.clone_service import get_clone_service, CloneService

router = APIRouter(prefix="/clone", tags=["Voice Cloning"])

@router.post("/synthesize")
async def clone_synthesize(
    text: str = Form(..., description="Text to speak"),
    language: str = Form("en", description="Language code (en, es, fr, de, etc.)"),
    files: List[UploadFile] = File(..., description="Reference audio samples (1-3 files, 3-10s each recommended)"),
    service: CloneService = Depends(get_clone_service)
):
    """
    Clone a voice from reference audio samples.
    
    Uses Coqui XTTS v2.
    WARNING: Heavy operation. May take 5-20 seconds depending on GPU.
    """
    
    # Validation
    if not files:
        raise HTTPException(status_code=400, detail="At least one reference audio file is required")
        
    temp_files = []
    
    try:
        # Save reference files
        for file in files:
            suffix = os.path.splitext(file.filename)[1] or ".wav"
            tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
            content = await file.read()
            tmp.write(content)
            tmp.close()
            temp_files.append(tmp.name)
            
        # Generate output path
        output_filename = f"cloned_{uuid.uuid4()}.wav"
        output_path = os.path.join(tempfile.gettempdir(), output_filename)
        
        # Synthesize
        service.clone_voice(
            text=text,
            speaker_wav_paths=temp_files,
            language=language,
            output_path=output_path
        )
        
        return FileResponse(
            output_path, 
            filename="cloned_speech.wav",
            media_type="audio/wav"
        )
        
    except ImportError:
        raise HTTPException(status_code=503, detail="Voice Cloning service not available (TTS library missing)")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        # Cleanup input files
        for p in temp_files:
            try:
                os.unlink(p)
            except Exception:
                pass
        # Note: Output file cleanup needs management in prod (background task or stream)

@router.get("/languages")
def get_languages(service: CloneService = Depends(get_clone_service)):
    return {"languages": service.get_supported_languages()}
