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
import base64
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
        
        # 12. WebSocket Heartbeat: Stale connection detection
        self.last_activity = asyncio.get_event_loop().time()
        self.timeout_seconds = 60.0 # 60s of complete inactivity (no ping, no audio)
        self.heartbeat_task = asyncio.create_task(self._check_timeout())
        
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
        Handles both binary audio chunks and JSON control messages.
        """
        import torch
        
        vad_model = await self.get_vad_model()
        
        try:
            while True:
                # Receive message (could be text JSON or binary audio)
                try:
                    message = await self.websocket.receive()
                except RuntimeError as e:
                    # Connection closed (e.g., "Cannot call 'receive' once a disconnect message has been received")
                    logger.info(f"WebSocket receive aborted: {e}")
                    break
                
                # Check for disconnect message type
                if message.get("type") == "websocket.disconnect":
                    logger.info("Received disconnect message, closing stream")
                    break
                
                # Handle text messages (ping, control)
                if "text" in message:
                    data = json.loads(message["text"])
                    msg_type = data.get("type", "")
                    
                    if msg_type == "ping":
                        # Respond with pong
                        await self.websocket.send_json({
                            "type": "pong",
                            "timestamp": data.get("timestamp", 0)
                        })
                        continue
                    elif msg_type == "start_recording":
                        # Reset buffer for new recording
                        self.audio_buffer = bytearray()
                        self.is_speech = False
                        self.silence_counter = 0
                        continue
                    elif msg_type == "stop_recording":
                        # Force process remaining buffer
                        if len(self.audio_buffer) > 0:
                            await transcription_callback(bytes(self.audio_buffer))
                            self.audio_buffer = bytearray()
                            self.is_speech = False
                            self.silence_counter = 0
                        continue
                    elif msg_type == "stt_stream":
                        # Handle recorded audio blob sent as base64
                        # Frontend sends: { type: "stt_stream", data: { audio: base64 } }
                        audio_data = data.get("data", {}).get("audio")
                        if audio_data:
                            try:
                                # Decode base64 audio
                                audio_bytes = base64.b64decode(audio_data)
                                
                                # The audio might be in various formats (WAV, MP3, etc.)
                                # Try to extract raw PCM if it's WAV, otherwise use as-is
                                # For now, assume it's already PCM or WAV format
                                # The transcribe_buffer function will handle WAV format
                                
                                logger.info(f"Received stt_stream with {len(audio_bytes)} bytes of audio")
                                
                                # Process the audio blob directly
                                await transcription_callback(audio_bytes)
                                
                            except Exception as e:
                                logger.error(f"Error processing stt_stream: {e}")
                                await self.websocket.send_json({
                                    "type": "error",
                                    "message": f"Failed to process audio: {str(e)}"
                                })
                        else:
                            logger.warning("stt_stream message missing audio data")
                            await self.websocket.send_json({
                                "type": "error",
                                "message": "Missing audio data in stt_stream message"
                            })
                        continue
                        # Unknown text message, log for debugging
                        logger.debug(f"Unknown message type: {msg_type}")
                        continue
                
                # Update activity for binary or valid JSON
                self.last_activity = asyncio.get_event_loop().time()
                
                # Handle binary audio data
                if "bytes" not in message:
                    continue
                    
                data = message["bytes"]
                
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
                    
                    # 4. Partial Result Tick: Transcribe every ~2 seconds of continuous speech
                    # 2s at 16kHz = 2000ms. 32ms chunks -> 2000/32 = ~62 chunks
                    buffer_duration_sec = len(self.audio_buffer) / (self.sample_rate * 2)
                    if buffer_duration_sec >= 2.0 and int(buffer_duration_sec * 10) % 20 == 0:
                        # Non-blocking partial transcription
                        asyncio.create_task(self._send_partial_transcription(bytes(self.audio_buffer), transcription_callback))
                else:
                    self.silence_counter += 1
                
                # Logic: If we were speaking and now it's silent enough -> Transcribe
                if self.is_speech and self.silence_counter > self.silence_limit:
                    if len(self.audio_buffer) > self.sample_rate * 0.5: # Min 0.5s audio
                        # Send for FINAL transcription
                        await transcription_callback(bytes(self.audio_buffer))
                    
                    # Reset
                    self.audio_buffer = bytearray()
                    self.is_speech = False
                    self.silence_counter = 0
                    
                # Force flush if buffer gets too big (e.g. 10 seconds)
                if len(self.audio_buffer) > self.sample_rate * 10 * 2: 
                    await transcription_callback(bytes(self.audio_buffer))
                    self.audio_buffer = bytearray()
                    self.is_speech = False
                    
        except asyncio.CancelledError:
            logger.info("Heartbeat task cancelled")
        except Exception as e:
            logger.error(f"Stream processing error: {e}")
            raise
        finally:
            self.heartbeat_task.cancel()

    async def _check_timeout(self):
        """Background task to close stale connections."""
        while True:
            await asyncio.sleep(10)
            now = asyncio.get_event_loop().time()
            if now - self.last_activity > self.timeout_seconds:
                logger.warning(f"🔌 Closing stale WebSocket connection (inactive for {self.timeout_seconds}s)")
                try:
                    await self.websocket.close(code=1000, reason="Inactivity timeout")
                except:
                    pass
                break

    async def _send_partial_transcription(self, audio_bytes: bytes, transcription_callback: Callable):
        """Helper to send partial (real-time) transcription results."""
        try:
            # We use the same callback but flag it as partial if possible, 
            # or just let the caller handle it. 
            # In our current transcribe_buffer, it doesn't distinguish.
            result = await transcribe_buffer(audio_bytes)
            if result.get("text"):
                await self.websocket.send_json({
                    "type": "partial_transcript",
                    "text": result["text"]
                })
        except Exception as e:
            logger.debug(f"Partial transcription failed (ignoring): {e}")


async def transcribe_buffer(audio_bytes: bytes, language: str = "en") -> dict:
    """
    Transcribe a focused audio buffer using faster-whisper.
    
    Handles both raw PCM audio bytes and audio files (WAV, MP3, etc.).
    If audio_bytes appears to be a WAV file (starts with RIFF header), uses it directly.
    Otherwise, assumes it's raw PCM and wraps it in a WAV container.
    """
    from app.services.stt_service import get_stt_service
    import tempfile
    import os
    
    stt_service = get_stt_service()
    
    # Check if audio_bytes is already a WAV file (starts with "RIFF")
    is_wav_file = audio_bytes.startswith(b'RIFF')
    
    if is_wav_file:
        # Already a WAV file, write directly
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
    else:
        # Assume raw PCM audio, wrap in WAV container
        # This handles the case where frontend sends raw audio data
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            with wave.open(tmp.name, 'wb') as wf:
                wf.setnchannels(1)  # Mono
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(16000)  # 16kHz sample rate
                wf.writeframes(audio_bytes)
            tmp_path = tmp.name
        
    try:
        # Fast transcription - transcribe() is async, must await
        result = await stt_service.transcribe(
            tmp_path,
            language=language,
            quality_mode=False
        )
        
        # Ensure result is a dict and not a coroutine
        if not isinstance(result, dict):
            logger.error(f"Transcription returned non-dict result: {type(result)}")
            return {"text": "", "error": "Invalid transcription result"}
        
        return {"text": result.get("text", "")}
        
    except Exception as e:
        logger.error(f"Transcription failed: {e}", exc_info=True)
        # Return error dict instead of raising to prevent coroutine issues
        return {"text": "", "error": str(e)}
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass
