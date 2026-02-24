"""
Sign-to-Speech Bridge Service
Orchestrates: Sign Language Recognition -> Text Buffering -> TTS
Enables "Signed Communication" to be spoken aloud.
"""

import logging
import asyncio
import time
from typing import Dict, Any, List
from collections import deque

from app.services.sign_recognition_service import get_sign_service
from app.services.tts_service import get_tts_service
from app.schemas.tts import SynthesisRequest

logger = logging.getLogger(__name__)

class SignBridgeService:
    """
    Bridges Sign Language Recognition with Text-to-Speech.
    Buffer Accumulation Strategy: Accumulate letters -> Word -> Sentence -> Speak.
    """
    
    def __init__(self):
        self.sign_service = get_sign_service()
        self.tts_service = get_tts_service()
        
        # Simple buffer for the current session
        # In a real app, this should be per-user/sessionID
        self.letter_buffer = []
        self.last_prediction_time = 0
        self.word_buffer = []
        
    async def process_sign_frame(self, frame_data: Any) -> Dict[str, Any]:
        """
        Process a single video frame for sign language and potentially trigger TTS.
        
        Args:
            frame_data: Image data (numpy array or similar)
            
        Returns:
            Dict with current prediction and built text.
        """
        # 1. Sign Recognition
        # Only 'SignRecognitionService.process_frame' exists based on earlier audit
        predictions = self.sign_service.process_frame(frame_data)
        
        if not predictions:
            return {"status": "no_hand_detected"}
            
        # Get highest confidence prediction
        top_pred = max(predictions, key=lambda p: p.confidence)
        
        # Debounce/Smoothing Logic (Simplified)
        # Only add letter if confidence > 0.8 and enough time passed
        current_time = time.time()
        
        result = {
            "current_sign": top_pred.letter,
            "confidence": top_pred.confidence,
            "buffer": "".join(self.letter_buffer),
            "spoken": False
        }
        
        if top_pred.confidence > 0.8 and (current_time - self.last_prediction_time) > 1.0:
             self.letter_buffer.append(top_pred.letter)
             self.last_prediction_time = current_time
             result["buffer"] = "".join(self.letter_buffer)
             
        return result

    async def speak_text(self, text: str, voice_id: str = "en-US-AriaNeural") -> Dict[str, Any]:
        """
        Trigger TTS for the accumulated text.
        """
        if not text:
            return {"error": "No text to speak"}
            
        tts_request = SynthesisRequest(
            text=text,
            voice=voice_id,
            language="en-US"
        )
        
        tts_result = await self.tts_service.synthesize(tts_request)
        
        # Clear buffer after speaking? Or keep it?
        # Usually clear for "chat" mode.
        self.letter_buffer = []
        
        return {
            "audio_content": tts_result.audio_content,
            "text_spoken": text
        }

    def clear_buffer(self):
        self.letter_buffer = []
        self.word_buffer = []

# Singleton
_sign_bridge = None

def get_sign_bridge_service() -> SignBridgeService:
    global _sign_bridge
    if _sign_bridge is None:
        _sign_bridge = SignBridgeService()
    return _sign_bridge
