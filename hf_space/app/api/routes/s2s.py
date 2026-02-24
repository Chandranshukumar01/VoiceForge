"""
Speech-to-Speech API Router
"""

import logging
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException

from app.services.speech_bridge_service import get_bridge_service, SpeechBridgeService
from app.core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/s2s", tags=["Speech-to-Speech"])
settings = get_settings()

@router.post("/process")
async def process_speech_to_speech(
    file: UploadFile = File(..., description="Audio file to process"),
    source_lang: str = Form("en", description="Source language code (e.g. 'en', 'hi')"),
    target_lang: str = Form("es", description="Target language code (e.g. 'es', 'fr')"),
    voice_id: Optional[str] = Form(None, description="Target TTS Voice ID"),
    bridge_service: SpeechBridgeService = Depends(get_bridge_service)
):
    """
    Process audio: Speech -> Text -> Translation -> Speech
    """
    try:
        # Read audio file
        audio_bytes = await file.read()
        
        result = await bridge_service.process_speech_to_speech(
            audio_bytes=audio_bytes,
            source_lang=source_lang,
            target_lang=target_lang,
            voice_id=voice_id
        )
        
        if "error" in result:
             raise HTTPException(status_code=400, detail=result["error"])
             
        return result
        
    except Exception as e:
        logger.error(f"S2S API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
