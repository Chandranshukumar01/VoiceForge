"""
Edge-TTS Text-to-Speech Service
Free, high-quality neural TTS using Microsoft Edge's speech synthesis
"""

import asyncio
import io
import logging
import edge_tts
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


# Available voice samples by language
VOICE_CATALOG = {
    "en-US": [
        {"name": "en-US-AriaNeural", "gender": "Female", "style": "professional"},
        {"name": "en-US-GuyNeural", "gender": "Male", "style": "casual"},
        {"name": "en-US-JennyNeural", "gender": "Female", "style": "friendly"},
        {"name": "en-US-ChristopherNeural", "gender": "Male", "style": "newscast"},
    ],
    "en-GB": [
        {"name": "en-GB-SoniaNeural", "gender": "Female", "style": "professional"},
        {"name": "en-GB-RyanNeural", "gender": "Male", "style": "casual"},
    ],
    "en-IN": [
        {"name": "en-IN-NeerjaNeural", "gender": "Female", "style": "professional"},
        {"name": "en-IN-PrabhatNeural", "gender": "Male", "style": "casual"},
    ],
    "hi-IN": [
        {"name": "hi-IN-SwaraNeural", "gender": "Female", "style": "professional"},
        {"name": "hi-IN-MadhurNeural", "gender": "Male", "style": "casual"},
    ],
    "es-ES": [
        {"name": "es-ES-ElviraNeural", "gender": "Female", "style": "professional"},
        {"name": "es-ES-AlvaroNeural", "gender": "Male", "style": "casual"},
    ],
    "es-MX": [
        {"name": "es-MX-DaliaNeural", "gender": "Female", "style": "professional"},
        {"name": "es-MX-JorgeNeural", "gender": "Male", "style": "casual"},
    ],
    "fr-FR": [
        {"name": "fr-FR-DeniseNeural", "gender": "Female", "style": "professional"},
        {"name": "fr-FR-HenriNeural", "gender": "Male", "style": "casual"},
    ],
    "de-DE": [
        {"name": "de-DE-KatjaNeural", "gender": "Female", "style": "professional"},
        {"name": "de-DE-ConradNeural", "gender": "Male", "style": "casual"},
    ],
    "ja-JP": [
        {"name": "ja-JP-NanamiNeural", "gender": "Female", "style": "professional"},
        {"name": "ja-JP-KeitaNeural", "gender": "Male", "style": "casual"},
    ],
    "ko-KR": [
        {"name": "ko-KR-SunHiNeural", "gender": "Female", "style": "professional"},
        {"name": "ko-KR-InJoonNeural", "gender": "Male", "style": "casual"},
    ],
    "zh-CN": [
        {"name": "zh-CN-XiaoxiaoNeural", "gender": "Female", "style": "professional"},
        {"name": "zh-CN-YunxiNeural", "gender": "Male", "style": "casual"},
    ],
}


class EdgeTTSService:
    """
    Text-to-Speech service using Microsoft Edge TTS (free, neural voices)
    """
    
    def __init__(self):
        """Initialize the Edge TTS service"""
        self._all_voices = None
    
    # Class-level cache
    _voices_cache = None

    async def get_voices(self, language: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get available voices
        """
        # Check cache
        if EdgeTTSService._voices_cache is None:
            try:
                voices = await edge_tts.list_voices()
                
                # Transform to our format
                formatted_voices = []
                for v in voices:
                    formatted_voices.append({
                        "name": v["ShortName"],
                        "display_name": v["ShortName"].replace("-", " ").split("Neural")[0].strip(),
                        "language_code": v["Locale"],
                        "gender": v["Gender"],
                        "voice_type": "Neural",
                    })
                
                EdgeTTSService._voices_cache = formatted_voices
            except Exception as e:
                logger.error(f"Failed to fetch voices from Edge TTS: {e}. Falling back to catalog.")
                # Fallback to catalog
                voices = []
                for lang, lang_voices in VOICE_CATALOG.items():
                    for v in lang_voices:
                        voices.append({
                            "name": v["name"],
                            "display_name": v["name"].replace("-", " ").replace("Neural", "").strip(),
                            "language_code": lang,
                            "gender": v["gender"],
                            "voice_type": "Neural",
                        })
                EdgeTTSService._voices_cache = voices
        
        voices = EdgeTTSService._voices_cache
            
        # Filter by language if specified
        if language:
            voices = [v for v in voices if v["language_code"].startswith(language)]
            
        return voices
    
    def get_voices_sync(self, language: Optional[str] = None) -> List[Dict[str, Any]]:
        """Synchronous wrapper for get_voices"""
        # Create a new event loop if necessary for sync wrapper
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
        if loop.is_running():
            # If loop is running, we can't block it.
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = asyncio.run_coroutine_threadsafe(self.get_voices(language), loop)
                return future.result()
        
        return loop.run_until_complete(self.get_voices(language))
    
    def build_ssml(
        self,
        text: str,
        voice: str = "en-US-AriaNeural",
        rate: str = "medium",
        pitch: str = "medium",
        emphasis: str = None,
        breaks: bool = True
    ) -> str:
        """
        Build SSML markup for advanced prosody control.
        
        Args:
            text: Plain text to convert
            voice: Voice name
            rate: Speed - 'x-slow', 'slow', 'medium', 'fast', 'x-fast' or percentage
            pitch: Pitch - 'x-low', 'low', 'medium', 'high', 'x-high' or Hz offset
            emphasis: Optional emphasis level - 'reduced', 'moderate', 'strong'
            breaks: Auto-insert breaks at punctuation
        
        Returns:
            SSML-formatted string
        """
        # Normalize rate/pitch values
        rate_value = rate if rate in ['x-slow', 'slow', 'medium', 'fast', 'x-fast'] else rate
        pitch_value = pitch if pitch in ['x-low', 'low', 'medium', 'high', 'x-high'] else pitch
        
        # Build SSML
        ssml_parts = ['<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">']
        ssml_parts.append(f'<voice name="{voice}">')
        ssml_parts.append(f'<prosody rate="{rate_value}" pitch="{pitch_value}">')
        
        if emphasis:
            ssml_parts.append(f'<emphasis level="{emphasis}">')
        
        # Auto-insert breaks for natural speech
        if breaks:
            import re
            # Add short breaks after commas, longer after periods
            processed_text = re.sub(r'([,;:])\s*', r'\1<break time="200ms"/>', text)
            processed_text = re.sub(r'([.!?])\s+', r'\1<break time="500ms"/>', processed_text)
            ssml_parts.append(processed_text)
        else:
            ssml_parts.append(text)
        
        if emphasis:
            ssml_parts.append('</emphasis>')
        
        ssml_parts.append('</prosody>')
        ssml_parts.append('</voice>')
        ssml_parts.append('</speak>')
        
        return ''.join(ssml_parts)
    
    async def synthesize_ssml(
        self,
        ssml_text: str,
        voice: str = "en-US-AriaNeural",
    ) -> bytes:
        """
        Synthesize speech from SSML markup.
        
        Args:
            ssml_text: SSML-formatted text
            voice: Voice name (for edge-tts communication)
        
        Returns:
            Audio bytes (MP3)
        """
        logger.info(f"Synthesizing SSML with voice: {voice}")
        
        # Edge TTS handles SSML natively
        communicate = edge_tts.Communicate(ssml_text, voice)
        
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        
        audio_buffer.seek(0)
        return audio_buffer.read()

    
    async def synthesize_stream(
        self,
        text: str,
        voice: str = "en-US-AriaNeural",
        rate: str = "+0%",
        pitch: str = "+0Hz",
    ):
        """
        Stream speech synthesis chunks.
        
        Optimized to stream sentence-by-sentence to reduce TTFB (Time To First Byte),
        avoiding full-text buffering issues.
        """
        import re
        
        # Split text into sentences to force incremental processing
        # This regex matches sentences ending with . ! ? or end of string
        # It keeps the proper punctuation.
        sentences = re.findall(r'[^.!?]+(?:[.!?]+|$)', text)
        if not sentences:
            sentences = [text]
            
        logger.info(f"Streaming {len(sentences)} sentences for low latency...")
            
        for sentence in sentences:
            if not sentence.strip():
                continue
                
            communicate = edge_tts.Communicate(sentence, voice, rate=rate, pitch=pitch)
            
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    yield chunk["data"]

    async def synthesize(
        self,
        text: str,
        voice: str = "en-US-AriaNeural",
        rate: str = "+0%",
        pitch: str = "+0Hz",
    ) -> bytes:
        """
        Synthesize speech from text
        
        Args:
            text: Text to synthesize
            voice: Voice name (e.g., 'en-US-AriaNeural')
            rate: Speaking rate adjustment (e.g., '+20%', '-10%')
            pitch: Pitch adjustment (e.g., '+5Hz', '-10Hz')
        
        Returns:
            Audio content as bytes (MP3 format)
        """
        # Reuse stream method to avoid duplication
        audio_buffer = io.BytesIO()
        async for chunk in self.synthesize_stream(text, voice, rate, pitch):
            audio_buffer.write(chunk)
        
        audio_buffer.seek(0)
        return audio_buffer.read()
    
    def synthesize_sync(
        self,
        text: str,
        voice: str = "en-US-AriaNeural",
        rate: str = "+0%",
        pitch: str = "+0Hz",
    ) -> bytes:
        """Synchronous wrapper for synthesize"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(self.synthesize(text, voice, rate, pitch))
    
    async def synthesize_to_response(
        self,
        text: str,
        voice: str = "en-US-AriaNeural",
        speaking_rate: float = 1.0,
        pitch: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Synthesize speech and return API-compatible response
        
        Args:
            text: Text to synthesize
            voice: Voice name
            speaking_rate: Rate multiplier (1.0 = normal, 1.5 = 50% faster)
            pitch: Pitch adjustment in semitones (-20 to +20)
        
        Returns:
            Dictionary with audio content and metadata
        """
        import base64
        import time
        
        start_time = time.time()
        
        # Convert rate/pitch to Edge TTS format
        rate_percent = int((speaking_rate - 1.0) * 100)
        rate_str = f"+{rate_percent}%" if rate_percent >= 0 else f"{rate_percent}%"
        pitch_str = f"+{int(pitch)}Hz" if pitch >= 0 else f"{int(pitch)}Hz"
        
        # Synthesize
        audio_bytes = await self.synthesize(text, voice, rate_str, pitch_str)
        
        processing_time = time.time() - start_time
        
        # Estimate duration (~150 chars per second at normal speed)
        estimated_duration = len(text) / 150 / speaking_rate
        
        return {
            "audio_content": base64.b64encode(audio_bytes).decode("utf-8"),
            "encoding": "MP3",
            "audio_size": len(audio_bytes),
            "duration_estimate": estimated_duration,
            "voice_used": voice,
            "processing_time": processing_time,
            "cached": False,
        }


# Singleton instance
_edge_tts_service: Optional[EdgeTTSService] = None


def get_edge_tts_service() -> EdgeTTSService:
    """Get or create the EdgeTTSService singleton"""
    global _edge_tts_service
    if _edge_tts_service is None:
        _edge_tts_service = EdgeTTSService()
    return _edge_tts_service
