"""
WebSocket Router for Real-Time Transcription
"""

import logging
import json
from typing import Dict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ws", tags=["WebSocket"])


class ConnectionManager:
    """Manages active WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, client_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected")
    
    async def send_json(self, client_id: str, data: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(data)


manager = ConnectionManager()


@router.websocket("/transcription/{client_id}")
async def websocket_transcription(websocket: WebSocket, client_id: str):
    """
    Real-time streaming transcription via WebSocket with VAD
    """
    await manager.connect(client_id, websocket)
    
    from app.services.ws_stt_service import StreamManager, transcribe_buffer
    
    stream_manager = StreamManager(websocket)
    
    async def handle_transcription(audio_bytes: bytes):
        """Callback for processing speech segments."""
        try:
            # Send processing status
            await manager.send_json(client_id, {"status": "processing"})
            
            # Transcribe
            result = await transcribe_buffer(audio_bytes)
            text = result.get("text", "").strip()
            
            if text:
                # Send result
                await manager.send_json(client_id, {
                    "text": text,
                    "is_final": True,
                    "status": "complete"
                })
                logger.info(f"Transcribed: {text}")
        except Exception as e:
            logger.error(f"Transcription callback error: {e}")
            await manager.send_json(client_id, {"error": str(e)})

    try:
        # Start processing loop
        await stream_manager.process_stream(handle_transcription)
        
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await manager.send_json(client_id, {"error": str(e)})
        except:
            pass
        manager.disconnect(client_id)


@router.websocket("/tts/{client_id}")
async def websocket_tts(websocket: WebSocket, client_id: str):
    """
    Real-time Text-to-Speech via WebSocket
    
    Protocol:
    - Client sends: JSON {"text": "...", "voice": "...", "rate": "...", "pitch": "..."}
    - Server sends: Binary audio chunks (MP3) followed by JSON {"status": "complete"}
    
    This achieves <500ms TTFB by streaming as chunks are generated.
    """
    await manager.connect(client_id, websocket)
    
    try:
        import edge_tts
        
        while True:
            # Receive synthesis request
            data = await websocket.receive_json()
            
            text = data.get("text", "")
            voice = data.get("voice", "en-US-AriaNeural")
            rate = data.get("rate", "+0%")
            pitch = data.get("pitch", "+0Hz")
            
            if not text:
                await websocket.send_json({"error": "No text provided"})
                continue
            
            logger.info(f"WebSocket TTS: Synthesizing '{text[:50]}...' with {voice}")
            
            # Stream audio chunks directly
            import time
            start_time = time.time()
            first_chunk_sent = False
            total_bytes = 0
            
            communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    await websocket.send_bytes(chunk["data"])
                    total_bytes += len(chunk["data"])
                    
                    if not first_chunk_sent:
                        ttfb = (time.time() - start_time) * 1000
                        logger.info(f"WebSocket TTS TTFB: {ttfb:.0f}ms")
                        first_chunk_sent = True
            
            # Send completion marker
            total_time = time.time() - start_time
            await websocket.send_json({
                "status": "complete",
                "total_bytes": total_bytes,
                "total_time_ms": round(total_time * 1000),
                "ttfb_ms": round(ttfb) if first_chunk_sent else None
            })
            
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket TTS error: {e}")
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass
        manager.disconnect(client_id)

