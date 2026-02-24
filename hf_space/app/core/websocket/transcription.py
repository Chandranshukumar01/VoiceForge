"""
WebSocket transcription streaming.
"""

import asyncio
import numpy as np
from typing import Optional, Dict, Any
import logging

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class TranscriptionStreamer:
    """Stream transcription over WebSocket"""
    
    def __init__(self, stt_service):
        self.stt_service = stt_service
        self.buffer_size = 16000  # 1 second at 16kHz
        self.audio_buffer = bytearray()
        self.is_streaming = False
    
    async def start_stream(self, websocket: WebSocket, config: Dict[str, Any]):
        """Start streaming session"""
        self.is_streaming = True
        await websocket.send_json({
            "type": "stream_start",
            "config": config
        })
    
    async def process_audio_chunk(self, websocket: WebSocket, audio_data: bytes):
        """Process incoming audio chunk"""
        self.audio_buffer.extend(audio_data)
        
        # Process when buffer is full
        if len(self.audio_buffer) >= self.buffer_size:
            audio_array = np.frombuffer(self.audio_buffer[:self.buffer_size], dtype=np.int16)
            
            # Transcribe
            try:
                result = await self.stt_service.transcribe_chunk(audio_array)
                
                await websocket.send_json({
                    "type": "partial",
                    "text": result.get("text", ""),
                    "is_final": False
                })
            except Exception as e:
                logger.error(f"Transcription error: {e}")
            
            # Keep remaining audio
            self.audio_buffer = self.audio_buffer[self.buffer_size:]
    
    async def finalize_stream(self, websocket: WebSocket):
        """Finalize and send complete transcription"""
        self.is_streaming = False
        
        # Process remaining audio
        if len(self.audio_buffer) > 0:
            audio_array = np.frombuffer(self.audio_buffer, dtype=np.int16)
            try:
                result = await self.stt_service.transcribe_chunk(audio_array)
                await websocket.send_json({
                    "type": "final",
                    "text": result.get("text", ""),
                    "is_final": True
                })
            except Exception as e:
                logger.error(f"Final transcription error: {e}")
        
        self.audio_buffer = bytearray()
