"""
Sign-to-Speech API Router
"""

import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Body
from pydantic import BaseModel

from app.services.sign_bridge_service import get_sign_bridge_service, SignBridgeService
from app.core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sign-bridge", tags=["Sign-to-Speech"])
settings = get_settings()

class SignTextRequest(BaseModel):
    text: str
    voice_id: Optional[str] = "en-US-AriaNeural"

@router.post("/speak")
async def speak_sign_text(
    request: SignTextRequest,
    bridge_service: SignBridgeService = Depends(get_sign_bridge_service)
):
    """
    Speak text derived from Sign Language.
    """
    try:
        result = await bridge_service.speak_text(
            text=request.text,
            voice_id=request.voice_id
        )
        if "error" in result:
             raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        logger.error(f"Sign-Bridge Speak Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process-frame")
async def process_frame(
    file: UploadFile = File(...),
    bridge_service: SignBridgeService = Depends(get_sign_bridge_service)
):
    """
    Process a video frame for sign recognition (Backend-side).
    Note: For real-time, client-side MediaPipe is preferred.
    """
    try:
        # Read image
        import numpy as np
        import cv2
        
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        result = await bridge_service.process_sign_frame(img)
        return result
    except Exception as e:
        logger.error(f"Sign-Bridge Frame Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
