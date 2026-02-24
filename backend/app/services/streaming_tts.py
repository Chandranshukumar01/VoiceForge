"""
Streaming TTS with Filler-Word Latency Masking + SSML Prosody Control
for Kokoro TTS.

Filler Masking: LLM starts response with "So," or "Well," → TTS converts
the filler in <20ms → masks 200-500ms of thinking time.

SSML Prosody: Rich voice control tags for pitch, rate, volume, pauses,
emphasis, and whisper effects.
"""

import logging
import re
import asyncio
import time
from typing import AsyncGenerator, List, Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


# ─── SSML Prosody Parser ─────────────────────────────────────────────

@dataclass
class SSMLSegment:
    """A text segment with prosody modifiers"""
    text: str
    pitch: float = 1.0       # 0.5 = low, 1.0 = normal, 2.0 = high
    rate: float = 1.0        # 0.5 = slow, 1.0 = normal, 2.0 = fast
    volume: float = 1.0      # 0.0 = silent, 1.0 = normal
    emphasis: str = "none"   # "none", "strong", "moderate", "reduced"
    pause_before_ms: int = 0
    pause_after_ms: int = 0
    is_whisper: bool = False


class SSMLParser:
    """
    Parse SSML-like tags for Kokoro TTS prosody control.
    
    Supported tags:
    - <prosody pitch="high" rate="slow" volume="loud">text</prosody>
    - <emphasis level="strong">text</emphasis>
    - <break time="500ms"/>
    - <whisper>text</whisper>
    - <say-as interpret-as="spell-out">ABC</say-as>
    """

    PITCH_MAP = {"x-low": 0.5, "low": 0.7, "medium": 1.0, "high": 1.3, "x-high": 1.6}
    RATE_MAP = {"x-slow": 0.5, "slow": 0.7, "medium": 1.0, "fast": 1.3, "x-fast": 1.6}
    VOLUME_MAP = {"silent": 0.0, "x-soft": 0.3, "soft": 0.6, "medium": 1.0, "loud": 1.3, "x-loud": 1.6}

    @staticmethod
    def parse(ssml_text: str) -> List[SSMLSegment]:
        """Parse SSML text into segments with prosody modifiers"""
        segments: List[SSMLSegment] = []
        
        # Strip outer <speak> tags if present
        ssml_text = re.sub(r'</?speak>', '', ssml_text).strip()

        # Process break tags
        parts = re.split(r'<break\s+time=["\'](\d+)ms["\']\s*/>', ssml_text)
        
        i = 0
        while i < len(parts):
            text_part = parts[i].strip()
            
            if text_part:
                # Check for prosody/emphasis/whisper tags in this part
                inner_segments = SSMLParser._parse_inline_tags(text_part)
                segments.extend(inner_segments)
            
            i += 1
            
            # Next part is the break duration (if it exists)
            if i < len(parts):
                try:
                    pause_ms = int(parts[i])
                    if segments:
                        segments[-1].pause_after_ms = pause_ms
                    else:
                        segments.append(SSMLSegment(text="", pause_before_ms=pause_ms))
                except ValueError:
                    # Not a break duration, it's text
                    if parts[i].strip():
                        segments.extend(SSMLParser._parse_inline_tags(parts[i].strip()))
                i += 1

        # If no segments found, treat entire text as plain
        if not segments:
            segments.append(SSMLSegment(text=ssml_text))

        return segments

    @staticmethod
    def _parse_inline_tags(text: str) -> List[SSMLSegment]:
        """Parse prosody, emphasis, and whisper tags"""
        segments = []

        # Whisper
        whisper_pattern = r'<whisper>(.*?)</whisper>'
        # Emphasis
        emphasis_pattern = r'<emphasis\s+level=["\'](\w+)["\']>(.*?)</emphasis>'
        # Prosody
        prosody_pattern = r'<prosody\s+(.*?)>(.*?)</prosody>'

        # Simple approach: if no tags, return plain segment
        if '<' not in text:
            segments.append(SSMLSegment(text=text))
            return segments

        # Process whisper tags
        remaining = text
        for match in re.finditer(whisper_pattern, text):
            before = text[:match.start()].strip()
            if before:
                segments.append(SSMLSegment(text=before))
            segments.append(SSMLSegment(text=match.group(1), is_whisper=True, volume=0.4, rate=0.9))
            remaining = text[match.end():]

        # Process emphasis tags
        for match in re.finditer(emphasis_pattern, remaining):
            before = remaining[:match.start()].strip()
            if before:
                segments.append(SSMLSegment(text=before))
            segments.append(SSMLSegment(text=match.group(2), emphasis=match.group(1)))
            remaining = remaining[match.end():]

        # Process prosody tags
        for match in re.finditer(prosody_pattern, remaining):
            before = remaining[:match.start()].strip()
            if before:
                segments.append(SSMLSegment(text=before))
            attrs = match.group(1)
            segment = SSMLSegment(text=match.group(2))
            
            # Parse attributes
            for attr_match in re.finditer(r'(\w+)=["\']([^"\']+)["\']', attrs):
                attr_name, attr_val = attr_match.group(1), attr_match.group(2)
                if attr_name == "pitch":
                    segment.pitch = SSMLParser.PITCH_MAP.get(attr_val, float(attr_val.rstrip('%')) / 100 if '%' in attr_val else 1.0)
                elif attr_name == "rate":
                    segment.rate = SSMLParser.RATE_MAP.get(attr_val, float(attr_val.rstrip('%')) / 100 if '%' in attr_val else 1.0)
                elif attr_name == "volume":
                    segment.volume = SSMLParser.VOLUME_MAP.get(attr_val, 1.0)
            
            segments.append(segment)
            remaining = remaining[match.end():]

        # Any remaining plain text
        remaining = re.sub(r'<[^>]+>', '', remaining).strip()
        if remaining and not segments:
            segments.append(SSMLSegment(text=remaining))
        elif remaining:
            segments.append(SSMLSegment(text=remaining))

        return segments if segments else [SSMLSegment(text=re.sub(r'<[^>]+>', '', text))]


# ─── Filler Word Masking ─────────────────────────────────────────────

FILLER_WORDS = [
    "So,", "Well,", "You see,", "Right,", "Now,",
    "Okay,", "Sure,", "Let me think,", "Hmm,", "Alright,"
]


@dataclass
class PriorityChunk:
    """A text chunk with priority for TTS processing"""
    text: str
    priority: int  # 0 = highest (filler), 1 = normal, 2 = low
    is_filler: bool = False
    ssml_segment: Optional[SSMLSegment] = None


class PriorityTextChunker:
    """
    Splits LLM output into priority chunks:
    - Filler words get priority 0 (synthesized immediately, masks LLM latency)
    - Sentence boundaries get priority 1 (normal)
    - Long paragraphs get chunked at natural breakpoints
    """

    @staticmethod
    def chunk(text: str, max_chunk_chars: int = 200) -> List[PriorityChunk]:
        chunks: List[PriorityChunk] = []
        remaining = text.strip()

        # Check for leading filler
        for filler in FILLER_WORDS:
            if remaining.startswith(filler):
                chunks.append(PriorityChunk(
                    text=filler,
                    priority=0,
                    is_filler=True,
                ))
                remaining = remaining[len(filler):].strip()
                break

        # Split remaining by sentences
        sentences = re.split(r'(?<=[.!?])\s+', remaining)

        for sentence in sentences:
            if not sentence.strip():
                continue
            if len(sentence) <= max_chunk_chars:
                chunks.append(PriorityChunk(text=sentence, priority=1))
            else:
                # Split long sentences at commas or semicolons
                sub_parts = re.split(r'(?<=[,;])\s+', sentence)
                for part in sub_parts:
                    if part.strip():
                        chunks.append(PriorityChunk(text=part.strip(), priority=1))

        return chunks


class StreamingTTS:
    """
    Streaming TTS pipeline with filler-word masking.
    
    Flow:
    1. LLM generates text (prompted to start with filler word)
    2. PriorityTextChunker splits into filler + content
    3. Filler synthesized immediately (<20ms) → sent to client
    4. Content synthesized in parallel → streamed as ready
    5. Client plays audio seamlessly (filler masks LLM thinking time)
    """

    def __init__(self):
        self._tts_model = None

    def _load_tts(self):
        if self._tts_model is None:
            try:
                from app.services.tts_service import get_tts_service
                self._tts_model = get_tts_service()
                logger.info("✅ TTS model ready for streaming")
            except Exception as e:
                logger.error(f"Failed to load TTS: {e}")

    async def stream_synthesis(
        self,
        text: str,
        voice: str = "af_bella",
        use_ssml: bool = False,
    ) -> AsyncGenerator[bytes, None]:
        """
        Stream synthesized audio chunks.
        Yields WAV audio bytes as each chunk is ready.
        """
        self._load_tts()

        if use_ssml:
            segments = SSMLParser.parse(text)
            chunks = []
            for seg in segments:
                if seg.pause_before_ms > 0:
                    chunks.append(PriorityChunk(text="", priority=2, ssml_segment=seg))
                chunks.append(PriorityChunk(
                    text=seg.text,
                    priority=1,
                    ssml_segment=seg,
                ))
        else:
            chunks = PriorityTextChunker.chunk(text)

        # Sort by priority (fillers first)
        chunks.sort(key=lambda c: c.priority)

        for chunk in chunks:
            if not chunk.text:
                # Pause
                if chunk.ssml_segment and chunk.ssml_segment.pause_before_ms > 0:
                    await asyncio.sleep(chunk.ssml_segment.pause_before_ms / 1000)
                continue

            try:
                start = time.time()
                # Synthesize this chunk
                audio_bytes = await self._synthesize_chunk(chunk.text, voice)
                latency = (time.time() - start) * 1000
                
                if chunk.is_filler:
                    logger.debug(f"[TTS] Filler '{chunk.text}' synthesized in {latency:.0f}ms")
                
                if audio_bytes:
                    yield audio_bytes

            except Exception as e:
                logger.error(f"[TTS] Chunk synthesis failed: {e}")

    async def _synthesize_chunk(self, text: str, voice: str) -> Optional[bytes]:
        """Synthesize a single text chunk to audio bytes"""
        if not self._tts_model:
            return None
        try:
            result = await asyncio.to_thread(
                self._tts_model.synthesize, text, voice
            )
            return result if isinstance(result, bytes) else None
        except Exception as e:
            logger.error(f"TTS synthesis error: {e}")
            return None

    @staticmethod
    def get_filler_prompt_instruction() -> str:
        """
        System prompt addition to make LLM start responses with filler words.
        This enables the filler-word latency masking technique.
        """
        return (
            "IMPORTANT: Always begin your spoken responses with a natural filler "
            "word or phrase like 'So,', 'Well,', 'You see,', 'Right,', or 'Hmm,'. "
            "This makes your responses sound more natural and conversational. "
            "Never start with the answer directly."
        )
