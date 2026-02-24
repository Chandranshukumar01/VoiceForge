from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel
import asyncio
import logging

from app.core.model_downloader import get_download_manager

router = APIRouter(prefix="/downloads", tags=["downloads"])
logger = logging.getLogger(__name__)

class DownloadRequest(BaseModel):
    model_id: str
    url: str

class DownloadStatusResponse(BaseModel):
    model_id: str
    status: str
    percentage: float
    downloaded_bytes: int
    total_bytes: int
    speed_bps: float
    error_msg: str = None

@router.post("/start", response_model=DownloadStatusResponse)
async def start_download(request: DownloadRequest):
    manager = get_download_manager()
    started = manager.start_download(request.model_id, request.url)
    
    if not started:
         # Already running, just return current status
         prog = manager.get_progress(request.model_id)
         if prog:
             return DownloadStatusResponse(
                 model_id=prog.model_id,
                 status=prog.status,
                 percentage=prog.percentage,
                 downloaded_bytes=prog.downloaded_bytes,
                 total_bytes=prog.total_bytes,
                 speed_bps=prog.speed_bps,
                 error_msg=prog.error_msg
             )
             
    return DownloadStatusResponse(
        model_id=request.model_id,
        status="starting",
        percentage=0.0,
        downloaded_bytes=0,
        total_bytes=0,
        speed_bps=0.0
    )

@router.post("/{model_id}/pause")
async def pause_download(model_id: str):
    manager = get_download_manager()
    if manager.pause_download(model_id):
        return {"status": "pausing"}
    raise HTTPException(status_code=404, detail="Active download not found")

@router.post("/{model_id}/resume")
async def resume_download(model_id: str):
    manager = get_download_manager()
    if manager.resume_download(model_id):
        return {"status": "resuming"}
    raise HTTPException(status_code=404, detail="Active download not found")

@router.post("/{model_id}/stop")
async def stop_download(model_id: str):
    manager = get_download_manager()
    if manager.stop_download(model_id):
        return {"status": "stopping"}
    raise HTTPException(status_code=404, detail="Active download not found")

@router.get("/{model_id}", response_model=DownloadStatusResponse)
async def get_download_status(model_id: str):
    manager = get_download_manager()
    prog = manager.get_progress(model_id)
    if prog:
        return DownloadStatusResponse(
             model_id=prog.model_id,
             status=prog.status,
             percentage=prog.percentage,
             downloaded_bytes=prog.downloaded_bytes,
             total_bytes=prog.total_bytes,
             speed_bps=prog.speed_bps,
             error_msg=prog.error_msg
         )
    
    # Check if we have saved state
    state = manager._load_state(model_id)
    if state:
         return DownloadStatusResponse(
             model_id=model_id,
             status=state["status"],
             percentage=min(100.0, (state["downloaded_bytes"] / state["total_bytes"]) * 100) if state["total_bytes"] > 0 else 0,
             downloaded_bytes=state["downloaded_bytes"],
             total_bytes=state["total_bytes"],
             speed_bps=0.0
         )
         
    raise HTTPException(status_code=404, detail="Download not found")

@router.websocket("/ws/{model_id}")
async def websocket_endpoint(websocket: WebSocket, model_id: str):
    await websocket.accept()
    manager = get_download_manager()
    
    # Store the original callback if it exists
    original_callback = manager.callbacks.get(model_id)

    async def ws_callback(prog):
        try:
            await websocket.send_json({
                "model_id": prog.model_id,
                "status": prog.status,
                "percentage": prog.percentage,
                "downloaded_mb": round(prog.downloaded_bytes / (1024*1024), 2),
                "total_mb": round(prog.total_bytes / (1024*1024), 2),
                "speed_mbps": round(prog.speed_bps / (1024*1024), 2),
                "error": prog.error_msg
            })
            
            # Call original callback too if we replaced one
            if original_callback:
                await original_callback(prog)
                
        except Exception as e:
            logger.error(f"WebSocket send failed: {e}")

    try:
        # Register our callback
        manager.register_callback(model_id, ws_callback)
        
        # Send initial state immediately
        prog = manager.get_progress(model_id)
        if prog:
            await ws_callback(prog)
            
        # Keep connection open
        while True:
            # We don't expect messages from client, but we need to keep connection alive
            # and detect if client disconnects
            message = await websocket.receive_text()
            if message == "ping":
                await websocket.send_text("pong")
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for {model_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        # Restore original callback
        if original_callback:
            manager.callbacks[model_id] = original_callback
        elif model_id in manager.callbacks:
            del manager.callbacks[model_id]
