"""
Audio Editing API Routes
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import FileResponse
from typing import List, Optional
import os
import shutil
import tempfile
import uuid

from app.services.audio_service import get_audio_service, AudioService

router = APIRouter(prefix="/audio", tags=["Audio Studio"])

@router.post("/trim")
async def trim_audio(
    file: UploadFile = File(..., description="Audio file"),
    start_sec: float = Form(..., description="Start time in seconds"),
    end_sec: float = Form(..., description="End time in seconds"),
    service: AudioService = Depends(get_audio_service)
):
    """Trim an audio file"""
    suffix = os.path.splitext(file.filename)[1] or ".mp3"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
        
    try:
        output_path = tmp_path.replace(suffix, f"_trimmed{suffix}")
        service.trim_audio(tmp_path, int(start_sec * 1000), int(end_sec * 1000), output_path)
        
        return FileResponse(
            output_path, 
            filename=f"trimmed_{file.filename}",
            background=None # Let FastAPI handle cleanup? No, we need custom cleanup or use background task
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    # Note: Temp files might persist. In prod, use a cleanup task.

@router.post("/merge")
async def merge_audio(
    files: List[UploadFile] = File(..., description="Files to merge"),
    format: str = Form("mp3", description="Output format"),
    service: AudioService = Depends(get_audio_service)
):
    """Merge multiple audio files"""
    temp_files = []
    try:
        for file in files:
            suffix = os.path.splitext(file.filename)[1] or ".mp3"
            tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
            content = await file.read()
            tmp.write(content)
            tmp.close()
            temp_files.append(tmp.name)
            
        output_filename = f"merged_{uuid.uuid4()}.{format}"
        output_path = os.path.join(tempfile.gettempdir(), output_filename)
        
        service.merge_audio(temp_files, output_path)
        
        return FileResponse(output_path, filename=output_filename)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for p in temp_files:
            try:
                os.unlink(p)
            except Exception:
                pass

@router.post("/convert")
async def convert_audio(
    file: UploadFile = File(..., description="Audio file"),
    target_format: str = Form(..., description="Target format (mp3, wav, flac, ogg)"),
    service: AudioService = Depends(get_audio_service)
):
    """Convert audio format"""
    suffix = os.path.splitext(file.filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
        
    try:
        output_path = service.convert_format(tmp_path, target_format)
        return FileResponse(
            output_path, 
            filename=f"{os.path.splitext(file.filename)[0]}.{target_format}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass
