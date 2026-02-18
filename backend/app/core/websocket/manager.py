"""
WebSocket manager for real-time streaming.
"""

import asyncio
from typing import Dict, Any, Optional
import logging

from fastapi import WebSocket, WebSocketDisconnect

from .connection import ConnectionManager
from .transcription import TranscriptionStreamer

logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    WebSocket streaming manager for real-time STT
    """
    
    def __init__(self, stt_service=None):
        self.connections = ConnectionManager()
        self.stt_service = stt_service
        self.streamers: Dict[str, TranscriptionStreamer] = {}
    
    async def handle_websocket(self, websocket: WebSocket, client_id: str):
        """Handle WebSocket connection lifecycle"""
        await self.connections.connect(websocket, client_id)
        
        # Create streamer for this client
        if self.stt_service:
            self.streamers[client_id] = TranscriptionStreamer(self.stt_service)
        
        try:
            while True:
                # Receive message
                data = await websocket.receive()
                
                # Handle different message types
                if data["type"] == "websocket.receive":
                    if "text" in data:
                        # Control message
                        message = data["text"]
                        await self._handle_control_message(client_id, websocket, message)
                    elif "bytes" in data:
                        # Audio data
                        audio_data = data["bytes"]
                        if client_id in self.streamers:
                            await self.streamers[client_id].process_audio_chunk(websocket, audio_data)
                
        except WebSocketDisconnect:
            logger.info(f"Client {client_id} disconnected")
        except Exception as e:
            logger.error(f"WebSocket error for {client_id}: {e}")
        finally:
            # Cleanup
            self.connections.disconnect(client_id)
            if client_id in self.streamers:
                del self.streamers[client_id]
    
    async def _handle_control_message(self, client_id: str, websocket: WebSocket, message: str):
        """Handle control messages"""
        import json
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "start":
                # Start streaming
                config = data.get("config", {})
                if client_id in self.streamers:
                    await self.streamers[client_id].start_stream(websocket, config)
            
            elif msg_type == "stop":
                # Stop streaming and finalize
                if client_id in self.streamers:
                    await self.streamers[client_id].finalize_stream(websocket)
                    await websocket.send_json({"type": "stream_end"})
            
            elif msg_type == "ping":
                # Heartbeat
                await websocket.send_json({"type": "pong"})
        
        except json.JSONDecodeError:
            logger.warning(f"Invalid JSON from {client_id}: {message[:100]}")


# Singleton
_websocket_manager: Optional[WebSocketManager] = None


def get_websocket_manager(stt_service=None) -> WebSocketManager:
    """Get singleton WebSocket manager"""
    global _websocket_manager
    if _websocket_manager is None:
        _websocket_manager = WebSocketManager(stt_service)
    return _websocket_manager
