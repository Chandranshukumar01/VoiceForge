"""
SOTA Unified Text-to-Speech Service
Powered by Kokoro TTS (82M)
100% Free, Local-First
"""

import logging
import base64
import time
import io
import torch
import numpy as np
from typing import Optional, List, Dict, Any
from app.core.config import get_settings
from app.core.adaptive import get_adaptive_manager

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self):
        self.settings = get_settings()
        self.adaptive = get_adaptive_manager()
        self.model_name = self.adaptive.get_tts_model_name()
        self._pipeline = None
        logger.info(f"🔊 TTS Service initialized with model: {self.model_name}")

    def _load_model(self):
        """Lazy load Kokoro TTS pipeline"""
        if self._pipeline is None:
            try:
                from kokoro import KPipeline
                logger.info(f"🔥 Loading Kokoro TTS pipeline...")
                # 'a' for American English, 'b' for British, etc.
                self._pipeline = KPipeline(lang_code='a')
                logger.info("✅ Kokoro TTS loaded")
            except Exception as e:
                logger.error(f"Failed to load Kokoro TTS: {e}")
                # Fallback to EdgeTTS would be here, but we want 100% free/local
                raise

    async def get_voices(self) -> List[Dict[str, str]]:
        """Get available Kokoro voices"""
        return [
            {"name": "af_bella", "gender": "Female", "description": "Soft and professional"},
            {"name": "af_sarah", "gender": "Female", "description": "Clear and energetic"},
            {"name": "am_adam", "gender": "Male", "description": "Deep and calm"},
            {"name": "am_michael", "gender": "Male", "description": "Natural and friendly"}
        ]

    async def synthesize(self, text: str, voice: str = "af_bella", speed: float = 1.0) -> Dict[str, Any]:
        """Synthesize speech using Kokoro TTS"""
        start_time = time.time()
        self._load_model()
        
        # Kokoro pipeline is a generator
        generator = self._pipeline(text, voice=voice, speed=speed, split_pattern=r'\n+')
        
        all_audio = []
        for gs, ps, audio in generator:
            all_audio.append(audio)
            
        if not all_audio:
            raise ValueError("TTS synthesis produced no audio")

        full_audio = np.concatenate(all_audio)
        
        # Convert to WAV bytes
        import soundfile as sf
        buffer = io.BytesIO()
        sf.write(buffer, full_audio, 24000, format='WAV')
        audio_bytes = buffer.getvalue()
        
        processing_time = time.time() - start_time

        return {
            "audio_content": base64.b64encode(audio_bytes).decode("utf-8"),
            "audio_size": len(audio_bytes),
            "voice_used": voice,
            "sample_rate": 24000,
            "processing_time": processing_time
        }

    async def synthesize_stream(self, text: str, voice: str = "af_bella", speed: float = 1.0):
        """Stream audio chunks from Kokoro"""
        self._load_model()
        generator = self._pipeline(text, voice=voice, speed=speed, split_pattern=r'\n+')

        import soundfile as sf
        for gs, ps, audio in generator:
            buffer = io.BytesIO()
            sf.write(buffer, audio, 24000, format='WAV')
            yield buffer.getvalue()

_tts_service = None

def get_tts_service() -> TTSService:
    global _tts_service
    if _tts_service is None:
        _tts_service = TTSService()
    return _tts_service
