"""
WebSocket Real-Time Transcription Streaming
Provides live streaming STT with chunked audio processing
"""

import asyncio
import json
import logging
from typing import Dict, Set, Optional
from datetime import datetime
import numpy as np

from fastapi import WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

logger = logging.getLogger(__name__)


class WebSocketConnectionManager:
    """Manages WebSocket connections for real-time transcription"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_metadata: Dict[str, dict] = {}
        
    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.connection_metadata[client_id] = {
            'connected_at': datetime.now().isoformat(),
            'transcript_buffer': [],
            'audio_buffer': b'',
            'language': 'en-US',
            'model': 'whisper-tiny'
        }
        logger.info(f"WebSocket client {client_id} connected")
        
    def disconnect(self, client_id: str):
        """Remove disconnected client"""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.connection_metadata:
            del self.connection_metadata[client_id]
        logger.info(f"WebSocket client {client_id} disconnected")
        
    async def send_message(self, client_id: str, message: dict):
        """Send message to specific client"""
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
            except Exception as e:
                logger.error(f"Error sending to {client_id}: {e}")
                
    async def broadcast(self, message: dict):
        """Broadcast to all connected clients"""
        disconnected = []
        for client_id, websocket in self.active_connections.items():
            try:
                await websocket.send_json(message)
            except Exception:
                disconnected.append(client_id)
        
        # Clean up disconnected
        for client_id in disconnected:
            self.disconnect(client_id)


class StreamingTranscriptionEngine:
    """
    Real-time streaming transcription engine
    Processes audio chunks and returns partial results
    """
    
    def __init__(self):
        self.manager = WebSocketConnectionManager()
        self.chunk_duration_ms = 500  # Process every 500ms
        self.overlap_ms = 100  # 100ms overlap for continuity
        
    async def handle_websocket(self, websocket: WebSocket, client_id: str):
        """Main WebSocket handler"""
        await self.manager.connect(websocket, client_id)
        
        try:
            while True:
                # Receive audio chunk
                message = await websocket.receive()
                
                if 'text' in message:
                    # Control message (JSON)
                    data = json.loads(message['text'])
                    await self._handle_control_message(client_id, data)
                    
                elif 'bytes' in message:
                    # Audio chunk
                    audio_chunk = message['bytes']
                    await self._process_audio_chunk(client_id, audio_chunk)
                    
        except WebSocketDisconnect:
            self.manager.disconnect(client_id)
        except Exception as e:
            logger.error(f"WebSocket error for {client_id}: {e}")
            self.manager.disconnect(client_id)
            
    async def _handle_control_message(self, client_id: str, data: dict):
        """Handle control messages (start, stop, config)"""
        msg_type = data.get('type')
        
        if msg_type == 'start':
            # Initialize transcription session
            self.manager.connection_metadata[client_id].update({
                'language': data.get('language', 'en-US'),
                'model': data.get('model', 'whisper-tiny'),
                'started_at': datetime.now().isoformat()
            })
            await self.manager.send_message(client_id, {
                'type': 'status',
                'status': 'started',
                'message': 'Transcription session started'
            })
            
        elif msg_type == 'stop':
            # Finalize and send complete transcript
            await self._finalize_transcription(client_id)
            
        elif msg_type == 'config':
            # Update configuration
            self.manager.connection_metadata[client_id].update(data.get('config', {}))
            await self.manager.send_message(client_id, {
                'type': 'status',
                'status': 'config_updated'
            })
            
    async def _process_audio_chunk(self, client_id: str, audio_chunk: bytes):
        """Process incoming audio chunk"""
        metadata = self.manager.connection_metadata[client_id]
        
        # Append to buffer
        metadata['audio_buffer'] += audio_chunk
        
        # Check if we have enough audio to process
        buffer_duration_ms = len(metadata['audio_buffer']) / 32  # Assuming 16kHz, 16-bit mono
        
        if buffer_duration_ms >= self.chunk_duration_ms:
            # Process chunk
            await self._transcribe_chunk(client_id)
            
    async def _transcribe_chunk(self, client_id: str):
        """Transcribe buffered audio chunk"""
        metadata = self.manager.connection_metadata[client_id]
        
        # Get audio buffer
        audio_buffer = metadata['audio_buffer']
        
        # Keep overlap for next chunk
        overlap_bytes = int(self.overlap_ms * 32)  # 100ms overlap
        audio_to_process = audio_buffer[:-overlap_bytes] if len(audio_buffer) > overlap_bytes else audio_buffer
        metadata['audio_buffer'] = audio_buffer[-overlap_bytes:]
        
        try:
            # Run STT on chunk (in thread pool to avoid blocking)
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                self._run_stt_sync, 
                audio_to_process,
                metadata['language'],
                metadata['model']
            )
            
            # Send partial result
            if result['text'].strip():
                await self.manager.send_message(client_id, {
                    'type': 'partial',
                    'text': result['text'],
                    'confidence': result.get('confidence', 0.0),
                    'timestamp': datetime.now().isoformat(),
                    'is_final': False
                })
                
                # Add to transcript buffer
                metadata['transcript_buffer'].append(result['text'])
                
        except Exception as e:
            logger.error(f"Transcription error for {client_id}: {e}")
            await self.manager.send_message(client_id, {
                'type': 'error',
                'error': 'Transcription failed',
                'details': str(e)
            })
            
    def _run_stt_sync(self, audio_bytes: bytes, language: str, model: str) -> dict:
        """Synchronous STT execution (runs in thread pool)"""
        try:
            # Convert bytes to numpy array
            audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
            
            # Normalize to float32 [-1, 1]
            audio_float = audio_array.astype(np.float32) / 32768.0
            
            # TODO: Integrate with actual STT service
            # For now, return mock result
            return {
                'text': f'[Streaming transcript chunk {len(audio_float)} samples]',
                'confidence': 0.85,
                'language': language
            }
            
        except Exception as e:
            logger.error(f"STT processing error: {e}")
            return {'text': '', 'confidence': 0.0, 'error': str(e)}
            
    async def _finalize_transcription(self, client_id: str):
        """Finalize and send complete transcript"""
        metadata = self.manager.connection_metadata[client_id]
        
        # Process any remaining audio
        if len(metadata['audio_buffer']) > 0:
            await self._transcribe_chunk(client_id)
        
        # Combine all transcript chunks
        full_transcript = ' '.join(metadata['transcript_buffer'])
        
        await self.manager.send_message(client_id, {
            'type': 'final',
            'text': full_transcript,
            'duration': len(metadata['transcript_buffer']) * self.chunk_duration_ms / 1000,
            'word_count': len(full_transcript.split()),
            'timestamp': datetime.now().isoformat()
        })
        
        # Reset buffer
        metadata['transcript_buffer'] = []
        metadata['audio_buffer'] = b''


# Singleton instance
_streaming_engine: Optional[StreamingTranscriptionEngine] = None


def get_streaming_engine() -> StreamingTranscriptionEngine:
    """Get singleton streaming engine"""
    global _streaming_engine
    if _streaming_engine is None:
        _streaming_engine = StreamingTranscriptionEngine()
    return _streaming_engine


def get_connection_manager() -> WebSocketConnectionManager:
    """Get connection manager"""
    return get_streaming_engine().manager
