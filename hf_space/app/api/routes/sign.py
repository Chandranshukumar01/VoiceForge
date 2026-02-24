"""
Sign Language API Routes
Provides WebSocket and REST endpoints for ASL recognition.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import numpy as np
import base64
import cv2
import logging
from typing import List

from ...services.sign_recognition_service import get_sign_service, SignPrediction
from ...services.sign_avatar_service import get_avatar_service
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sign", tags=["Sign Language"])

class TextToSignRequest(BaseModel):
    text: str


@router.get("/health")
async def sign_health():
    """Check if sign recognition service is available"""
    try:
        service = get_sign_service()
        return {"status": "ready", "service": "SignRecognitionService"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.post("/recognize")
async def recognize_sign(file: UploadFile = File(..., description="Image of hand sign")):
    """
    Recognize ASL letter from a single image.
    
    Upload an image containing a hand sign to get the predicted letter.
    """
    try:
        # Read image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Get predictions
        service = get_sign_service()
        predictions = service.process_frame(image)
        
        if not predictions:
            return JSONResponse({
                "success": True,
                "predictions": [],
                "message": "No hands detected in image"
            })
        
        return JSONResponse({
            "success": True,
            "predictions": [
                {
                    "letter": p.letter,
                    "confidence": p.confidence
                }
                for p in predictions
            ]
        })
        
    except Exception as e:
        logger.error(f"Sign recognition error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/live")
async def sign_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for real-time sign language recognition.
    
    Client sends base64-encoded JPEG frames, server responds with predictions.
    
    Protocol:
    - Client sends: {"frame": "<base64 jpeg>"}
    - Server sends: {"predictions": [{"letter": "A", "confidence": 0.8}]}
    """
    await websocket.accept()
    service = get_sign_service()
    
    logger.info("Sign language WebSocket connected")
    
    try:
        while True:
            # Receive frame from client
            data = await websocket.receive_json()
            
            if "frame" not in data:
                await websocket.send_json({"error": "Missing 'frame' field"})
                continue
            
            # Decode base64 image
            try:
                frame_data = base64.b64decode(data["frame"])
                nparr = np.frombuffer(frame_data, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if frame is None:
                    await websocket.send_json({"error": "Invalid frame data"})
                    continue
                    
            except Exception as e:
                await websocket.send_json({"error": f"Frame decode error: {e}"})
                continue
            
            # Process frame
            predictions = service.process_frame(frame)
            
            # Send results
            await websocket.send_json({
                "predictions": [
                    {
                        "letter": p.letter,
                        "confidence": round(p.confidence, 2)
                    }
                    for p in predictions
                ]
            })
            
    except WebSocketDisconnect:
        logger.info("Sign language WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close(code=1011, reason=str(e))


@router.get("/alphabet")
async def get_alphabet():
    """Get list of supported ASL letters"""
    return {
        "supported_letters": list("ABCDILUVWY5"),  # Currently implemented
        "note": "J and Z require motion tracking (coming soon)"
    }


@router.post("/animate")
async def animate_text(request: TextToSignRequest):
    """
    Convert text to sign language animation sequence (Finger Spelling).
    """
    try:
        service = get_avatar_service()
        sequence = service.text_to_glosses(request.text)
        
        return {
            "success": True,
            "sequence": sequence,
            "count": len(sequence)
        }
    except Exception as e:
        logger.error(f"Animation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
