"""
Unified Text-to-Speech Service
Combines Microsoft Edge TTS (Cloud/Free) and MeloTTS (Local/Fast)
"""

import asyncio
import io
import logging
import base64
import time
import edge_tts
from typing import Optional, List, Dict, Any, Union
from app.core.config import get_settings
from app.schemas.tts import SynthesisRequest, SynthesisResponse, VoiceInfo, VoiceListResponse

settings = get_settings()

logger = logging.getLogger(__name__)

# Try importing MeloTTS
try:
    from melotts.api import TTS as MeloTTS
    MELO_AVAILABLE = True
except ImportError:
    try:
        from melo.api import TTS as MeloTTS
        MELO_AVAILABLE = True
    except ImportError:
        MELO_AVAILABLE = False
        logger.warning("MeloTTS not found, falling back to edge-tts only")

# Voice Catalog (from Edge TTS Service)
VOICE_CATALOG = {
    "en-US": [
        {"name": "en-US-AriaNeural", "gender": "Female", "style": "professional"},
        {"name": "en-US-GuyNeural", "gender": "Male", "style": "casual"},
        {"name": "en-US-JennyNeural", "gender": "Female", "style": "friendly"},
    ],
    "en-GB": [
        {"name": "en-GB-SoniaNeural", "gender": "Female", "style": "professional"},
        {"name": "en-GB-RyanNeural", "gender": "Male", "style": "casual"},
    ],
    # Add other languages as needed...
}

class TTSService:
    """
    Unified TTS Service facade
    """
    _voices_cache = None

    def __init__(self):
        # Primary: MeloTTS (faster, CPU-optimized)
        self.melo_model = None
        if MELO_AVAILABLE:
            try:
                # Initialize standard English model on CPU
                self.melo_model = MeloTTS(language='EN', device='cpu')
                logger.info("✅ MeloTTS initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize MeloTTS: {e}")
                
    async def get_voices(self, language_code: Optional[str] = None) -> VoiceListResponse:
        """Get available voices"""
        voices_list = []
        
        # 1. Edge TTS Voices
        if self._voices_cache is None:
            try:
                edge_voices = await edge_tts.list_voices()
                for v in edge_voices:
                    voices_list.append(VoiceInfo(
                        name=v["ShortName"],
                        language_code=v["Locale"],
                        language_name=v["Locale"], # Placeholder
                        ssml_gender=v["Gender"],
                        natural_sample_rate=24000,
                        voice_type="Neural",
                        display_name=v["ShortName"].replace("Microsoft Server Speech Text to Speech Voice (", "").replace(")", "")
                    ))
                self._voices_cache = voices_list
            except Exception as e:
                logger.error(f"Failed to fetch Edge voices: {e}")
                # Fallback to catalog if needed
                pass
        else:
            voices_list = self._voices_cache

        # 2. Add MeloTTS Voice (if available)
        if self.melo_model:
            voices_list.insert(0, VoiceInfo(
                name="melo-en-us",
                language_code="en-US",
                language_name="English (US)",
                ssml_gender="Female",
                natural_sample_rate=44100,
                voice_type="MeloTTS (Fast)",
                display_name="Melo Fast English"
            ))

        # Filter
        if language_code:
            voices_list = [v for v in voices_list if v.language_code.lower().startswith(language_code.lower())]
            
        return VoiceListResponse(voices=voices_list, total=len(voices_list))

    async def synthesize(self, request: SynthesisRequest) -> SynthesisResponse:
        """
        Synthesize speech from request
        """
        start_time = time.time()
        
        # Determine backend
        use_melo = MELO_AVAILABLE and self.melo_model and request.language.startswith("en") and (request.voice == "melo-en-us" or not request.voice)
        
        audio_bytes = b""
        voice_used = request.voice or "en-US-AriaNeural"
        
        try:
            if use_melo:
                # MeloTTS Synthesis
                voice_used = "melo-en-us"
                # Melo API usually writes to file, we need to read it back or use internal method
                # Using temp file for robustness with Melo
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                    temp_path = f.name
                
                try:
                    # Speed adjustment roughly mapped
                    speed_val = 1.0 # default
                    if request.speaking_rate != 1.0:
                        speed_val = request.speaking_rate

                    self.melo_model.tts_to_file(request.text, self.melo_model.hps.data.spk2id['EN-US'], temp_path, speed=speed_val)
                    
                    with open(temp_path, "rb") as f:
                        audio_bytes = f.read()
                finally:
                    if os.path.exists(temp_path):
                        os.unlink(temp_path)
            else:
                # Edge TTS Fallback
                rate_str = f"+{int((request.speaking_rate - 1.0) * 100)}%"
                pitch_str = f"+{int(request.pitch)}Hz"
                
                communicate = edge_tts.Communicate(request.text, voice_used, rate=rate_str, pitch=pitch_str)
                buffer = io.BytesIO()
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        buffer.write(chunk["data"])
                audio_bytes = buffer.getvalue()

            processing_time = time.time() - start_time
            
            return SynthesisResponse(
                audio_content=base64.b64encode(audio_bytes).decode("utf-8"),
                audio_size=len(audio_bytes),
                duration_estimate=len(request.text) / 15 / request.speaking_rate, # Rough estimate
                voice_used=voice_used,
                language=request.language,
                encoding="MP3" if not use_melo else "WAV",
                sample_rate=24000 if not use_melo else 44100,
                processing_time=processing_time
            )

        except Exception as e:
            logger.error(f"Synthesis failed: {e}")
            raise

    async def synthesize_stream(self, request: SynthesisRequest):
        """Stream audio chunks"""
        # For streaming, EdgeTTS is native. Melo doesn't stream easily yet.
        # Force EdgeTTS for streaming endpoints for now unless Melo buffers.
        
        rate_str = f"+{int((request.speaking_rate - 1.0) * 100)}%"
        pitch_str = f"+{int(request.pitch)}Hz"
        voice = request.voice or "en-US-AriaNeural"
        
        communicate = edge_tts.Communicate(request.text, voice, rate=rate_str, pitch=pitch_str)
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                yield chunk["data"]

import tempfile
import os

# Singleton
_tts_service = None

def get_tts_service() -> TTSService:
    global _tts_service
    if _tts_service is None:
        _tts_service = TTSService()
    return _tts_service
