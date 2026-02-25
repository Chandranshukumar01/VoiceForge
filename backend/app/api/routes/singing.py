"""
Singing Voice Synthesis (SVS) API Router
"""

import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from app.services.singing_service import get_singing_service, UnifiedSVSService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/singing", tags=["Singing Voice Synthesis"])

@router.post("/synthesize")
async def synthesize_singing(
    lyrics: str,
    voice_hash: str,
    midi_data: Optional[Dict[str, Any]] = None,
    service: UnifiedSVSService = Depends(get_singing_service)
):
    """
    Synthesize singing from lyrics and a reference voice.
    Zero-shot spectral sing-style conversion.
    """
    try:
        return await service.synthesize_singing(
            lyrics=lyrics,
            reference_audio_hash=voice_hash,
            midi_data=midi_data
        )
    except Exception as e:
        logger.error(f"Singing synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
