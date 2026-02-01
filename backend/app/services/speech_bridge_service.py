"""
Speech-to-Speech Bridge Service
Orchestrates the full pipeline: Audio -> STT -> Translation -> TTS -> Audio
Enables low-latency "Instant Translation" conversations.
"""

import logging
import asyncio
import time
from typing import Dict, Any, Optional

from app.services.whisper_stt_service import get_whisper_stt_service
from app.services.translation_service import get_translation_service
from app.services.tts_service import get_tts_service
from app.schemas.tts import SynthesisRequest

logger = logging.getLogger(__name__)

class SpeechBridgeService:
    """
    Orchestrates Speech-to-Speech translation using local/hybrid services.
    """
    
    def __init__(self):
        self.stt_service = get_whisper_stt_service()
        self.translation_service = get_translation_service()
        self.tts_service = get_tts_service()
        
    async def process_speech_to_speech(
        self,
        audio_bytes: bytes,
        source_lang: str,
        target_lang: str,
        voice_id: str = "en-US-AriaNeural"
    ) -> Dict[str, Any]:
        """
        Execute the full Speech-to-Speech pipeline.
        
        Args:
            audio_bytes: Raw audio data
            source_lang: Source language code (e.g., 'hi', 'es')
            target_lang: Target language code (e.g., 'en')
            voice_id: TTS Voice ID for the output
            
        Returns:
            Dict containing:
            - source_text: Transcribed text
            - translated_text: Translated text
            - audio_content: Base64 encoded output audio (MP3/WAV)
            - metadata: Timing and model info
        """
        start_time = time.time()
        timings = {}
        
        try:
            # 1. STT: Transcribe Audio
            # Use quality_mode=False for speed
            t0 = time.time()
            stt_result = self.stt_service.transcribe_bytes(
                audio_bytes, 
                language=source_lang, 
                quality_mode=False
            )
            source_text = stt_result.get("text", "").strip()
            timings["stt_ms"] = int((time.time() - t0) * 1000)
            
            if not source_text:
                return {
                    "error": "No speech detected",
                    "timings": timings
                }

            # 2. Translation: Text-to-Text
            # Handle potential language code differences (e.g., 'hin' vs 'hi')
            # Translation service expects 2-letter codes mostly
            t1 = time.time()
            src_code = source_lang.split("-")[0].lower()
            tgt_code = target_lang.split("-")[0].lower()
            
            # Simple mapping if needed, but service handles standard codes
            trans_result = self.translation_service.translate_with_pivot(
                text=source_text,
                source_lang=src_code,
                target_lang=tgt_code
            )
            translated_text = trans_result.get("translated_text", "")
            timings["translation_ms"] = int((time.time() - t1) * 1000)

            # 3. TTS: Synthesize Translated Text
            t2 = time.time()
            tts_request = SynthesisRequest(
                text=translated_text,
                voice=voice_id,
                language=target_lang,
                speaking_rate=1.0
            )
            
            tts_result = await self.tts_service.synthesize(tts_request)
            timings["tts_ms"] = int((time.time() - t2) * 1000)
            
            total_time = time.time() - start_time
            
            return {
                "source_text": source_text,
                "translated_text": translated_text,
                "audio_content": tts_result.audio_content, # Base64
                "source_lang": source_lang,
                "target_lang": target_lang,
                "voice_used": tts_result.voice_used,
                "timings": {
                    **timings,
                    "total_ms": int(total_time * 1000)
                }
            }
            
        except Exception as e:
            logger.error(f"Speech-to-Speech failed: {e}")
            raise e

# Singleton
_bridge_service = None

def get_bridge_service() -> SpeechBridgeService:
    global _bridge_service
    if _bridge_service is None:
        _bridge_service = SpeechBridgeService()
    return _bridge_service
