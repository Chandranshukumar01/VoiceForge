import os
import aiohttp
import asyncio
import logging
import json
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, Any, Optional, Callable, Coroutine
import time

logger = logging.getLogger(__name__)

@dataclass
class DownloadProgress:
    model_id: str
    total_bytes: int
    downloaded_bytes: int
    speed_bps: float
    status: str  # "downloading", "paused", "completed", "error"
    error_msg: Optional[str] = None
    
    @property
    def percentage(self) -> float:
        if self.total_bytes == 0:
            return 0.0
        return min(100.0, (self.downloaded_bytes / self.total_bytes) * 100)

class ModelDownloadManager:
    """Manages downloading large ML models with pause/resume and WebSocket progress"""
    
    def __init__(self, models_dir: str = None):
        if models_dir:
            self.models_dir = Path(models_dir)
        else:
            self.models_dir = Path.home() / ".cache" / "voiceforge" / "models"
            
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        # State tracking
        self.active_tasks: Dict[str, asyncio.Task] = {}
        self.progress: Dict[str, DownloadProgress] = {}
        self.pause_events: Dict[str, asyncio.Event] = {}
        self.stop_events: Dict[str, asyncio.Event] = {}
        self.callbacks: Dict[str, Callable[[DownloadProgress], Coroutine]] = {}
        
    def _get_model_path(self, model_id: str) -> Path:
        return self.models_dir / f"{model_id}.bin"
        
    def _get_resume_path(self, model_id: str) -> Path:
        return self.models_dir / f"{model_id}.bin.part"
        
    def _get_state_path(self, model_id: str) -> Path:
        return self.models_dir / f"{model_id}.state.json"

    def register_callback(self, model_id: str, callback: Callable[[DownloadProgress], Coroutine]):
        """Register a callback for progress updates (e.g. sending over WebSocket)"""
        self.callbacks[model_id] = callback
        
    async def _notify_progress(self, model_id: str):
        if model_id in self.callbacks and model_id in self.progress:
            try:
                await self.callbacks[model_id](self.progress[model_id])
            except Exception as e:
                logger.error(f"Error in download progress callback: {e}")

    async def _save_state(self, model_id: str):
        state_file = self._get_state_path(model_id)
        prog = self.progress.get(model_id)
        if prog:
            state = {
                "total_bytes": prog.total_bytes,
                "downloaded_bytes": prog.downloaded_bytes,
                "status": prog.status
            }
            with open(state_file, "w") as f:
                json.dump(state, f)

    def _load_state(self, model_id: str) -> Optional[Dict[str, Any]]:
        state_file = self._get_state_path(model_id)
        if state_file.exists():
            try:
                with open(state_file, "r") as f:
                    return json.load(f)
            except Exception:
                pass
        return None

    async def _download_task(self, model_id: str, url: str):
        part_path = self._get_resume_path(model_id)
        final_path = self._get_model_path(model_id)
        
        # Resume configuration
        headers = {}
        initial_downloaded = 0
        if part_path.exists():
            initial_downloaded = part_path.stat().st_size
            headers['Range'] = f'bytes={initial_downloaded}-'
            logger.info(f"Resuming {model_id} from byte {initial_downloaded}")

        self.progress[model_id] = DownloadProgress(
            model_id=model_id,
            total_bytes=0, # Will update from Content-Length
            downloaded_bytes=initial_downloaded,
            speed_bps=0.0,
            status="downloading"
        )
        
        stop_event = self.stop_events[model_id]
        pause_event = self.pause_events[model_id]
        pause_event.set() # Unpaused by default
        
        chunk_size = 1024 * 1024 # 1MB chunk
        last_update_time = time.time()
        last_downloaded = initial_downloaded
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status not in (200, 206):
                        raise Exception(f"HTTP Error {response.status}")
                        
                    total_bytes = int(response.headers.get('Content-Length', 0))
                    if response.status == 200:
                        self.progress[model_id].total_bytes = total_bytes
                    elif response.status == 206:
                         self.progress[model_id].total_bytes = initial_downloaded + total_bytes
                         
                    mode = 'ab' if response.status == 206 else 'wb'

                    with open(part_path, mode) as f:
                        async for chunk in response.content.iter_chunked(chunk_size):
                            if stop_event.is_set():
                                self.progress[model_id].status = "stopped"
                                await self._save_state(model_id)
                                await self._notify_progress(model_id)
                                return

                            # Handle pausing
                            if not pause_event.is_set():
                                self.progress[model_id].status = "paused"
                                self.progress[model_id].speed_bps = 0.0
                                await self._save_state(model_id)
                                await self._notify_progress(model_id)
                                await pause_event.wait()
                                
                                # Resume
                                self.progress[model_id].status = "downloading"
                                last_update_time = time.time()
                                last_downloaded = self.progress[model_id].downloaded_bytes

                            f.write(chunk)
                            self.progress[model_id].downloaded_bytes += len(chunk)

                            # Throttle updates (e.g. 2 times per second)
                            now = time.time()
                            if now - last_update_time >= 0.5:
                                dt = now - last_update_time
                                dx = self.progress[model_id].downloaded_bytes - last_downloaded
                                self.progress[model_id].speed_bps = dx / dt
                                
                                last_update_time = now
                                last_downloaded = self.progress[model_id].downloaded_bytes
                                await self._notify_progress(model_id)

            # Move verified file to final path
            part_path.rename(final_path)
            self.progress[model_id].status = "completed"
            self.progress[model_id].speed_bps = 0.0
            
            # Clean up state
            state_file = self._get_state_path(model_id)
            if state_file.exists():
                state_file.unlink()
                
            await self._notify_progress(model_id)
            logger.info(f"Download completed for {model_id}")

        except Exception as e:
            logger.error(f"Download failed for {model_id}: {e}")
            self.progress[model_id].status = "error"
            self.progress[model_id].error_msg = str(e)
            await self._save_state(model_id)
            await self._notify_progress(model_id)
        finally:
            if model_id in self.active_tasks:
                del self.active_tasks[model_id]

    def start_download(self, model_id: str, url: str) -> bool:
        """Strarts a download task in the background"""
        if model_id in self.active_tasks:
            return False # already running

        self.pause_events[model_id] = asyncio.Event()
        self.stop_events[model_id] = asyncio.Event()
        
        task = asyncio.create_task(self._download_task(model_id, url))
        self.active_tasks[model_id] = task
        return True

    def pause_download(self, model_id: str) -> bool:
        if model_id in self.pause_events:
            self.pause_events[model_id].clear()
            return True
        return False

    def resume_download(self, model_id: str) -> bool:
        if model_id in self.pause_events:
            self.pause_events[model_id].set()
            return True
        return False

    def stop_download(self, model_id: str) -> bool:
        if model_id in self.stop_events:
            self.stop_events[model_id].set()
            return True
        return False

    def get_progress(self, model_id: str) -> Optional[DownloadProgress]:
        return self.progress.get(model_id)

_download_manager = None
def get_download_manager() -> ModelDownloadManager:
    global _download_manager
    if _download_manager is None:
        _download_manager = ModelDownloadManager()
    return _download_manager
