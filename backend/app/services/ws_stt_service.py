"""
WebSocket STT Service
Handles real-time audio streaming, VAD (Voice Activity Detection), and Whisper transcription
"""

import asyncio
import logging
import numpy as np
import io
import wave
import json
from typing import Optional, List, Callable, Awaitable
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class StreamManager:
    """
    Manages audio stream buffer and VAD logic.
    """
    
    def __init__(
        self,
        websocket: WebSocket,
        sample_rate: int = 16000,
        chunk_size: int = 512,  # 32ms at 16kHz
        vad_threshold: float = 0.5,
    ):
        self.websocket = websocket
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.vad_threshold = vad_threshold
        
        # Audio buffer
        self.audio_buffer = bytearray()
        # VAD state
        self.is_speech = False
        self.silence_counter = 0
        # Trigger transcription after this many chunks of silence
        self.silence_limit = 15  # ~500ms
        
        # Silero VAD model (lazy load)
        self._vad_model = None
        
    async def get_vad_model(self):
        """Lazy load Silero VAD."""
        if self._vad_model is None:
            try:
                import torch
                # Load Silero VAD from torch hub
                model, utils = torch.hub.load(
                    repo_or_dir='snakers4/silero-vad',
                    model='silero_vad',
                    force_reload=False,
                    onnx=False
                )
                self._vad_model = model
            except Exception as e:
                logger.error(f"Failed to load VAD model: {e}")
                raise
        return self._vad_model
    
    async def process_stream(self, transcription_callback: Callable[[bytes], Awaitable[None]]):
        """
        Process incoming audio stream.
        1. Receive chunk
        2. Run VAD
        3. Buffer speech
        4. Trigger transcription on silence
        """
        import torch
        
        vad_model = await self.get_vad_model()
        
        try:
            while True:
                # Receive raw audio bytes
                data = await self.websocket.receive_bytes()
                
                # Convert to float32 tensor for VAD
                audio_np = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
                if len(audio_np) < 512:
                    continue
                    
                audio_tensor = torch.from_numpy(audio_np)
                
                # Run VAD
                speech_prob = vad_model(audio_tensor, self.sample_rate).item()
                
                if speech_prob > self.vad_threshold:
                    self.is_speech = True
                    self.silence_counter = 0
                    self.audio_buffer.extend(data)
                else:
                    self.silence_counter += 1
                
                # Logic: If we were speaking and now it's silent enough -> Transcribe
                if self.is_speech and self.silence_counter > self.silence_limit:
                    if len(self.audio_buffer) > self.sample_rate * 0.5: # Min 0.5s audio
                        # Send for transcription
                        await transcription_callback(bytes(self.audio_buffer))
                    
                    # Reset
                    self.audio_buffer = bytearray()
                    self.is_speech = False
                    self.silence_counter = 0
                    
                # Force flush if buffer gets too big (e.g. 5 seconds)
                if len(self.audio_buffer) > self.sample_rate * 5 * 2: # 16kHz * 5s * 2 bytes/sample
                    await transcription_callback(bytes(self.audio_buffer))
                    self.audio_buffer = bytearray()
                    self.is_speech = False
                    
        except Exception as e:
            logger.error(f"Stream processing error: {e}")
            raise


async def transcribe_buffer(audio_bytes: bytes, language: str = "en") -> dict:
    """
    Transcribe a focused audio buffer using faster-whisper.
    """
    from app.services.whisper_stt_service import get_whisper_stt_service
    import tempfile
    import os
    
    stt_service = get_whisper_stt_service()
    
    # Write to temp WAV (faster-whisper reads files)
    # TODO: Modify faster-whisper service to accept bytes directly if possible
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        with wave.open(tmp.name, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2) # 16-bit
            wf.setframerate(16000)
            wf.writeframes(audio_bytes)
        tmp_path = tmp.name
        
    try:
        # Fast transcription (beam_size=1, no word timestamps for speed)
        model = stt_service.get_optimal_model(language)
        segments, _ = model.transcribe(
            tmp_path,
            language=language,
            beam_size=1, # Greedy decoding for speed
            search_proposals_in_sgm_limit=0,
            best_of=1,
        )
        
        full_text = " ".join([s.text for s in segments]).strip()
        return {"text": full_text}
        
    finally:
        try:
            os.unlink(tmp_path)
        except:
            pass
