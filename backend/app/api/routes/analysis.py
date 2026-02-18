"""
Analysis API Routes
Endpoints for Emotion and Sentiment Analysis
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from typing import Dict, Any
import logging
import os
import shutil
import tempfile

from app.services.emotion_service import get_emotion_service
from app.services.nlp_service import get_nlp_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.post("/emotion/audio")
async def analyze_audio_emotion(
    file: UploadFile = File(..., description="Audio file to analyze"),
):
    """
    Analyze emotions in an audio file using Wav2Vec2.
    Returns dominant emotion and probability distribution.
    """
    service = get_emotion_service()
    
    # Save to temp file
    suffix = os.path.splitext(file.filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
        
    try:
        result = service.analyze_audio(tmp_path)
        return result
    except Exception as e:
        logger.error(f"Emotion analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


@router.post("/sentiment/text")
async def analyze_text_sentiment(
    text: str = Form(..., description="Text to analyze"),
):
    """
    Analyze text sentiment (polarity and subjectivity).
    """
    nlp_service = get_nlp_service()
    try:
        return nlp_service.analyze_sentiment(text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
