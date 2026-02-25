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
import json
import re
import numpy as np
import soundfile as sf
from typing import Dict, Any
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

        # 12. P3: Pronunciation Lexicon
        self.lexicon_path = os.path.join(os.getcwd(), "tts_lexicon.json")
        self.lexicon = self._load_lexicon()

    def _load_kokoro(self):
        if self._pipeline is None:
            try:
                from kokoro import KPipeline
                self._pipeline = KPipeline(lang_code='a')
                logger.info("✅ Kokoro TTS loaded")
            except Exception as e:
                logger.error(f"Failed to load Kokoro TTS: {e}")
                self._pipeline = False # Mark as failed

    def _load_lexicon(self) -> Dict[str, str]:
        """Load custom pronunciation mapping from disk"""
        if os.path.exists(self.lexicon_path):
            try:
                with open(self.lexicon_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load TTS lexicon: {e}")
        return {}

    def _apply_lexicon(self, text: str) -> str:
        """Replace words with custom pronunciations from lexicon"""
        if not self.lexicon:
            return text

        processed_text = text
        for word, replacement in self.lexicon.items():
            # Whole word replacement only
            pattern = re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE)
            processed_text = pattern.sub(replacement, processed_text)

        if processed_text != text:
            logger.info(f"📖 Lexicon applied: '{text[:20]}...' -> '{processed_text[:20]}...'")
        return processed_text

    async def get_voices(self, language_code: str = None) -> Dict[str, Any]:
        """Unified voice listing from Kokoro and EdgeTTS"""
        # Kokoro Voices
        kokoro_voices = [
            {"name": "af_bella", "display_name": "Bella (Local)", "gender": "Female",
             "provider": "Kokoro", "language": "en-US"},
            {"name": "af_sarah", "display_name": "Sarah (Local)", "gender": "Female",
             "provider": "Kokoro", "language": "en-US"},
            {"name": "am_adam", "display_name": "Adam (Local)", "gender": "Male",
             "provider": "Kokoro", "language": "en-US"},
            {"name": "am_michael", "display_name": "Michael (Local)", "gender": "Male",
             "provider": "Kokoro", "language": "en-US"},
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

        # Apply Pronunciation Lexicon
        text = self._apply_lexicon(text)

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
            "duration": len(audio_bytes) / (24000 * 2),  # 24kHz 16-bit mono = 48000 bytes/sec
            "processing_time": time.time() - start_time
        }

    async def _synthesize_edge(self, text: str, voice: str, speed: float) -> Dict[str, Any]:
        import edge_tts
        diff = speed - 1
        abs_diff = abs(diff)
        rate_str = f"+{int(diff * 100)}%" if diff >= 0 else f"-{int(abs_diff * 100)}%"

        # Check if text is SSML
        is_ssml = text.strip().startswith("<speak")

        if is_ssml:
            communicate = edge_tts.Communicate(text, voice, rate=rate_str)
        else:
            communicate = edge_tts.Communicate(text, voice, rate=rate_str)

        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])

        audio_bytes = audio_buffer.getvalue()
        # Edge MP3s usually have variable bitrate, but we can estimate or just return duration: 0 for now
        # Actually, let's use a standard bitrate or just measure if we were to decode,
        # but for MP3 it's tricky without a decoder. We'll return estimated duration for MP3.
        return {
            "audio_content": base64.b64encode(audio_bytes).decode("utf-8"),
            "audio_size": len(audio_bytes),
            "voice_used": voice,
            "encoding": "MP3",
            "duration": len(text) / 15,  # MP3 estimate fallback
            "processing_time": 0
        }

def get_tts_service() -> TTSService:
    return TTSService()
