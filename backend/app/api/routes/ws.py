"""
WebSocket Router for Real-Time Transcription

# NOTE: Intentionally tested via E2E in Flutter client - see /docs/testing_strategy.md
# Unit testing ASGI WebSockets via pytest-asyncio is highly brittle and tests the mock framework more than the logic.
"""

import asyncio
import logging
import json
import uuid
from typing import Dict, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ws", tags=["WebSocket"])
settings = get_settings()


class ConnectionManager:
    """Manages active WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self._send_semaphore = asyncio.Semaphore(100)  # Limit concurrent sends (Section 9.2 backpressure)
    
    async def _send_with_backpressure(self, ws: WebSocket, send_fn):
        """Apply backpressure to prevent overwhelming slow consumers (Section 9.2)"""
        async with self._send_semaphore:
            # Ensure send_fn is callable and returns a coroutine
            if not callable(send_fn):
                logger.error(f"send_fn is not callable: {type(send_fn)}")
                return
            coro = send_fn()
            if not asyncio.iscoroutine(coro):
                logger.error(f"send_fn did not return a coroutine: {type(coro)}")
                return
            await coro
    
    async def connect(self, client_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected")
    
    async def send_json(self, client_id: str, data: dict):
        if client_id not in self.active_connections:
            return
        
        # Ensure data is a dict and not a coroutine or None
        if data is None:
            logger.warning(f"Attempted to send None data to {client_id}")
            return
        if not isinstance(data, dict):
            logger.error(f"Attempted to send non-dict data to {client_id}: {type(data)}")
            data = {"error": f"Invalid data type: {type(data)}"}
        
        ws = self.active_connections[client_id]
        # Section 9.2: Backpressure - Starlette WebSocket doesn't expose buffer,
        # use application-level flow control via semaphore
        await self._send_with_backpressure(ws, lambda: ws.send_json(data))


manager = ConnectionManager()


async def verify_websocket_auth(
    websocket: WebSocket,
    token: Optional[str]
) -> Optional[Dict]:
    """
    Verify WebSocket authentication via query parameter token.
    Returns user info if authenticated, None if auth is disabled or optional.
    """
    # Skip auth if token not provided and auth is optional
    if not token:
        if settings.debug:
            logger.debug("WebSocket connection without token (debug mode)")
            return None
        # In production, require token
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Authentication required"
        )
        return None
    
    try:
        # Validate JWT token
        from app.core.auth import SECRET_KEY, ALGORITHM
        from jose import jwt
        
        # Decode JWT
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if not user_id:
            raise ValueError("No user ID in token")
        
        # Load user from database
        db = SessionLocal()
        try:
            uuid_obj = uuid.UUID(user_id)
            user = db.query(User).filter(User.id == uuid_obj).first()
            if user and user.is_active:
                return {"user_id": str(user.id), "email": user.email}
            else:
                raise ValueError("User not found or inactive")
        finally:
            db.close()
            
    except Exception as e:
        logger.warning(f"WebSocket auth failed: {e}")
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Invalid authentication token"
        )
        return None


@router.websocket("/transcription/{client_id}")
async def websocket_transcription(
    websocket: WebSocket,
    client_id: str,
    token: Optional[str] = Query(None)
):
    """
    Real-time streaming transcription via WebSocket with VAD
    
    Authentication (optional in debug, required in production):
    - Pass JWT token via query parameter: ?token=<jwt_token>
    - Or use API key in X-API-Key header (if supported)
    """
    logger.info(f"WebSocket connection attempt from {client_id}")
    
    # Validate client_id format (basic sanitization)
    if len(client_id) > 100 or not client_id.replace("-", "").replace("_", "").isalnum():
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Invalid client_id format"
        )
        return
    
    # Verify authentication (optional in debug mode)
    auth_info = await verify_websocket_auth(websocket, token)
    if auth_info is None and not settings.debug:
        # Auth failed and we're in production
        return
    
    try:
        await manager.connect(client_id, websocket)
        logger.info(f"WebSocket accepted for {client_id}" + (f" (user: {auth_info.get('email')})" if auth_info else ""))
    except Exception as e:
        logger.error(f"Failed to accept WebSocket: {e}")
        return
    
    try:
        from app.services.ws_stt_service import StreamManager, transcribe_buffer
        logger.info(f"Imported StreamManager for {client_id}")
    except Exception as e:
        logger.error(f"Failed to import StreamManager: {e}")
        await manager.send_json(client_id, {"error": f"Import failed: {e}"})
        manager.disconnect(client_id)
        return
    
    try:
        stream_manager = StreamManager(websocket)
        logger.info(f"StreamManager created for {client_id}")
    except Exception as e:
        logger.error(f"Failed to create StreamManager: {e}")
        await manager.send_json(client_id, {"error": f"Init failed: {e}"})
        manager.disconnect(client_id)
        return
    
    async def handle_transcription(audio_bytes: bytes):
        """Callback for processing speech segments with progress tracking."""
        try:
            import time
            start_time = time.time()
            audio_duration = len(audio_bytes) / 16000 / 2  # Assuming 16kHz 16bit
            
            logger.info(f"Processing transcription for {client_id}, audio size: {len(audio_bytes)}, duration: {audio_duration:.1f}s")
            
            # Progress: Starting (0%)
            await manager.send_json(client_id, {
                "type": "progress",
                "stage": "transcription",
                "progress": 0,
                "status": "starting",
                "message": "Starting transcription...",
                "audio_duration": round(audio_duration, 1)
            })
            
            # Progress: Loading model (25%)
            await manager.send_json(client_id, {
                "type": "progress", 
                "stage": "transcription",
                "progress": 25,
                "status": "loading",
                "message": "Loading AI model..."
            })
            
            # Transcribe
            result = await transcribe_buffer(audio_bytes)
            
            # Ensure result is a dict and not a coroutine
            if not isinstance(result, dict):
                logger.error(f"transcribe_buffer returned non-dict: {type(result)}")
                raise ValueError(f"Invalid transcription result: {type(result)}")
            
            # Progress: Processing (75%)
            await manager.send_json(client_id, {
                "type": "progress",
                "stage": "transcription", 
                "progress": 75,
                "status": "processing",
                "message": "Processing speech..."
            })
            
            text = result.get("text", "").strip()
            if "error" in result:
                logger.warning(f"Transcription error: {result.get('error')}")
            processing_time = time.time() - start_time
            
            if text:
                # Progress: Complete (100%)
                await manager.send_json(client_id, {
                    "type": "progress",
                    "stage": "transcription",
                    "progress": 100,
                    "status": "complete",
                    "message": "Transcription complete!",
                    "processing_time": round(processing_time, 2)
                })
                
                # Send final result
                await manager.send_json(client_id, {
                    "type": "transcription",
                    "text": text,
                    "is_final": True,
                    "status": "complete",
                    "processing_time": round(processing_time, 2),
                    "rtf": round(audio_duration / processing_time, 2) if processing_time > 0 else 0
                })
                logger.info(f"Transcribed for {client_id}: {text[:50]}... in {processing_time:.2f}s")
            else:
                await manager.send_json(client_id, {
                    "type": "progress",
                    "stage": "transcription",
                    "progress": 100,
                    "status": "complete",
                    "message": "No speech detected"
                })
                
        except Exception as e:
            error_msg = str(e) if e else "Unknown error"
            logger.error(f"Transcription callback error for {client_id}: {error_msg}", exc_info=True)
            try:
                await manager.send_json(client_id, {
                    "type": "progress",
                    "stage": "transcription",
                    "progress": 0,
                    "status": "error",
                    "message": f"Error: {error_msg}"
                })
                await manager.send_json(client_id, {"error": error_msg})
            except Exception as send_error:
                logger.error(f"Failed to send error message: {send_error}")

    try:
        # Send ready status
        await manager.send_json(client_id, {"type": "ready", "status": "connected"})
        logger.info(f"Sent ready status to {client_id}")
        
        # Start processing loop
        logger.info(f"Starting process_stream for {client_id}")
        await stream_manager.process_stream(handle_transcription)
        
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for {client_id}")
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error for {client_id}: {e}", exc_info=True)
        try:
            await manager.send_json(client_id, {"error": str(e)})
        except:
            pass
        manager.disconnect(client_id)


@router.websocket("/tts/{client_id}")
async def websocket_tts(
    websocket: WebSocket,
    client_id: str,
    token: Optional[str] = Query(None)
):
    """
    Real-time Text-to-Speech via WebSocket
    
    Protocol:
    - Client sends: JSON {"text": "...", "voice": "...", "rate": "...", "pitch": "..."}
    - Server sends: Binary audio chunks (MP3) followed by JSON {"status": "complete"}
    
    This achieves <500ms TTFB by streaming as chunks are generated.
    
    Authentication (optional in debug, required in production):
    - Pass JWT token via query parameter: ?token=<jwt_token>
    """
    # Validate client_id format
    if len(client_id) > 100 or not client_id.replace("-", "").replace("_", "").isalnum():
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Invalid client_id format"
        )
        return
    
    # Verify authentication
    auth_info = await verify_websocket_auth(websocket, token)
    if auth_info is None and not settings.debug:
        return
    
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

