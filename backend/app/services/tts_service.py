"""
SOTA Unified Text-to-Speech Service
Powered by Kokoro TTS (82M) & Edge TTS (Fallback)
100% Free, Local-First Priority
"""

import logging
import base64
import time
import io
import os
import asyncio
import numpy as np
import soundfile as sf
from typing import Optional, List, Dict, Any
from app.core.config import get_settings
from app.core.adaptive import get_adaptive_manager

from app.core.tier_config import get_current_config

logger = logging.getLogger(__name__)

class TTSService:
    _instance = None
    _lock = asyncio.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(TTSService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.settings = get_settings()
        self.adaptive = get_adaptive_manager()
        
        # Check tier configuration
        self.tier_config = get_current_config()
        self._pipeline = None
        self._initialized = True
        
        if self.tier_config.tts_enabled:
            logger.info(f"🔊 TTS Service initialized - Model: {self.tier_config.tts_model}")
        else:
            logger.warning("🔊 TTS Service disabled in current tier")

    def _load_kokoro(self):
        if self._pipeline is None:
            try:
                from kokoro import KPipeline
                self._pipeline = KPipeline(lang_code='a')
                logger.info("✅ Kokoro TTS loaded")
            except Exception as e:
                logger.error(f"Failed to load Kokoro TTS: {e}")
                self._pipeline = False # Mark as failed

    async def get_voices(self, language_code: str = None) -> Dict[str, Any]:
        """Unified voice listing from Kokoro and EdgeTTS"""
        # Kokoro Voices
        kokoro_voices = [
            {"name": "af_bella", "display_name": "Bella (Local)", "gender": "Female", "provider": "Kokoro", "language": "en-US"},
            {"name": "af_sarah", "display_name": "Sarah (Local)", "gender": "Female", "provider": "Kokoro", "language": "en-US"},
            {"name": "am_adam", "display_name": "Adam (Local)", "gender": "Male", "provider": "Kokoro", "language": "en-US"},
            {"name": "am_michael", "display_name": "Michael (Local)", "gender": "Male", "provider": "Kokoro", "language": "en-US"},
        ]

        # Add EdgeTTS voices if needed or available
        try:
            import edge_tts
            all_edge_voices = await edge_tts.list_voices()
            edge_formatted = [
                {
                    "name": v["ShortName"],
                    "display_name": v["ShortName"].split("Neural")[0].replace("-", " "),
                    "gender": v["Gender"],
                    "provider": "EdgeTTS",
                    "language": v["Locale"]
                }
                for v in all_edge_voices
            ]
        except Exception:
            edge_formatted = []

        combined = kokoro_voices + edge_formatted
        if language_code:
            combined = [v for v in combined if v["language"].startswith(language_code.split("-")[0])]
            
        return {"voices": combined, "total": len(combined)}

    async def synthesize(self, request_or_text: Any, voice: str = None, speed: float = 1.0) -> Dict[str, Any]:
        start_time = time.time()
        
        # Parse inputs
        if hasattr(request_or_text, "text"):
            text = request_or_text.text
            voice = voice or request_or_text.voice or "af_bella"
            speed = getattr(request_or_text, "speaking_rate", speed)
            lang = getattr(request_or_text, "language", "en-US")
        else:
            text = request_or_text
            voice = voice or "af_bella"
            lang = "en-US"

        # Routing Logic
        if voice.startswith("af_") or voice.startswith("am_"):
            # Use Kokoro
            self._load_kokoro()
            if self._pipeline:
                generator = self._pipeline(text, voice=voice, speed=speed)
                all_audio = [audio for _, _, audio in generator]
                full_audio = np.concatenate(all_audio)

                buffer = io.BytesIO()
                sf.write(buffer, full_audio, 24000, format='WAV')
                audio_bytes = buffer.getvalue()
                encoding = "WAV"
            else:
                # Fallback to EdgeTTS Bella if Kokoro fails
                return await self._synthesize_edge(text, "en-US-AvaNeural", speed)
        else:
            # Use EdgeTTS
            return await self._synthesize_edge(text, voice, speed)

        return {
            "audio_content": base64.b64encode(audio_bytes).decode("utf-8"),
            "audio_size": len(audio_bytes),
            "voice_used": voice,
            "language": lang,
            "encoding": encoding,
            "sample_rate": 24000,
            "duration_estimate": len(text) / 15, # heuristic
            "processing_time": time.time() - start_time
        }

    async def _synthesize_edge(self, text: str, voice: str, speed: float) -> Dict[str, Any]:
        import edge_tts
        rate_str = f"+{int((speed-1)*100)}%" if speed >= 1 else f"-{int((1-speed)*100)}%"
        communicate = edge_tts.Communicate(text, voice, rate=rate_str)

        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])

        audio_bytes = audio_buffer.getvalue()
        return {
            "audio_content": base64.b64encode(audio_bytes).decode("utf-8"),
            "audio_size": len(audio_bytes),
            "voice_used": voice,
            "encoding": "MP3",
            "processing_time": 0 # simplified
        }

def get_tts_service() -> TTSService:
    return TTSService()
