"""
SOTA Speech-to-Text API Router
"""

import logging
from typing import Optional, List
from fastapi import APIRouter, UploadFile, File, Form, Depends, Request
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.controllers.stt_controller import stt_controller
from app.services.diarization_service import get_diarization_service
from app.core.limiter import limiter

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/stt", tags=["Speech-to-Text"])

@router.post("/upload")
@limiter.limit("10/minute")
async def transcribe_upload(
    request: Request,
    file: UploadFile = File(..., description="Audio file to transcribe"),
    language: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
):
    """
    Transcribe an uploaded audio file asynchronously using SOTA Whisper Large v3 Turbo.
    100% Free, Local-First.
    """
    return await stt_controller.process_upload(db, file)

@router.get("/result/{transcript_id}")
async def get_transcription_result(
    transcript_id: str,
    db: Session = Depends(get_db),
):
    """Get the result of a transcription task"""
    return await stt_controller.get_results(db, transcript_id)

@router.get("/languages")
async def get_supported_languages():
    """Get list of SOTA-supported languages"""
    from app.core.config import get_settings
    settings = get_settings()
    return {"languages": settings.supported_languages_list}

@router.post("/upload/diarize")
@limiter.limit("5/minute")
async def diarize_upload(
    request: Request,
    file: UploadFile = File(..., description="Audio file to diarize"),
    num_speakers: Optional[int] = Form(None),
    min_speakers: Optional[int] = Form(None),
    max_speakers: Optional[int] = Form(None),
    language: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """
    Transcribe and diarize an uploaded audio file.
    Uses Pyannote 3.1 + WhisperX for state-of-the-art accuracy.
    """
    # For now, we'll implement a simplified synchronous version or
    # better yet, a task-based version.
    # Given the controller pattern, let's keep it consistent.
    return await stt_controller.process_diarization(db, file, num_speakers, language)
