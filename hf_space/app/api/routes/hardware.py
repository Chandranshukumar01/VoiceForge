"""
Hardware Monitoring API
Real-time CPU, GPU, RAM, and disk metrics for VoiceForge
"""

from fastapi import APIRouter, WebSocket, Query, status
from pydantic import BaseModel
from typing import Dict, Any, Optional
import psutil
import time
import asyncio
import logging
import uuid
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models import User

settings = get_settings()

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/hardware", tags=["Hardware Monitoring"])


class HardwareStatus(BaseModel):
    timestamp: float
    cpu: Dict[str, Any]
    memory: Dict[str, Any]
    gpu: Optional[Dict[str, Any]]
    disk: Dict[str, Any]


def get_gpu_info() -> Optional[Dict[str, Any]]:
    """Get NVIDIA GPU info using nvidia-smi parsing (primary) and pynvml (fallback)"""
    try:
        # Try nvidia-smi parsing first (works on Windows without NVML library issues)
        try:
            import subprocess
            result = subprocess.run(
                ['nvidia-smi', '--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw',
                 '--format=csv,noheader,nounits'],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.returncode == 0 and result.stdout.strip():
                parts = result.stdout.strip().split(', ')
                if len(parts) >= 5:
                    return {
                        "available": True,
                        "name": parts[0].strip(),
                        "utilization_percent": float(parts[1]) if parts[1].strip() else None,
                        "memory_used_gb": round(float(parts[2]) / 1024, 2) if parts[2].strip() else None,
                        "memory_total_gb": round(float(parts[3]) / 1024, 2) if parts[3].strip() else None,
                        "temperature_c": float(parts[4]) if parts[4].strip() else None,
                        "power_draw_w": float(parts[5]) if len(parts) > 5 and parts[5].strip() else None,
                        "note": "Full metrics via nvidia-smi"
                    }
        except Exception as e:
            logger.debug(f"nvidia-smi detailed query failed: {e}")
        
        # Fallback to PyTorch detection
        import torch
        torch_cuda_available = torch.cuda.is_available()
        torch_gpu_name = None
        if torch_cuda_available:
            try:
                torch_gpu_name = torch.cuda.get_device_name(0)
            except Exception:
                pass
        
        # Try NVML as last resort
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            gpu_util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            gpu_mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            gpu_temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            gpu_name = pynvml.nvmlDeviceGetName(handle)
            
            return {
                "available": True,
                "name": gpu_name.decode() if isinstance(gpu_name, bytes) else gpu_name,
                "utilization_percent": gpu_util.gpu,
                "memory_used_gb": round(gpu_mem.used / 1024**3, 2),
                "memory_total_gb": round(gpu_mem.total / 1024**3, 2),
                "temperature_c": gpu_temp,
                "power_draw_w": None,
                "note": "Full metrics via NVML"
            }
        except Exception:
            pass
        
        # Basic detection only
        if torch_gpu_name:
            return {
                "available": True,
                "name": torch_gpu_name,
                "utilization_percent": None,
                "memory_used_gb": None,
                "memory_total_gb": None,
                "temperature_c": None,
                "power_draw_w": None,
                "note": "Basic detection via PyTorch (nvidia-smi/NVML unavailable)"
            }
        
        return {"available": False, "error": "No GPU detected"}
        
    except Exception as e:
        logger.debug(f"GPU detection failed: {e}")
        return {"available": False, "error": str(e)}


@router.get("/status", response_model=HardwareStatus)
async def get_hardware_status():
    """Get current hardware utilization"""
    
    # CPU metrics
    cpu_percent = psutil.cpu_percent(interval=0.1)
    cpu_freq = psutil.cpu_freq()
    cpu_cores = psutil.cpu_count(logical=True)
    cpu_physical = psutil.cpu_count(logical=False)
    
    # Memory metrics
    memory = psutil.virtual_memory()
    
    # Disk metrics
    disk = psutil.disk_usage('/')
    
    # GPU metrics
    gpu_info = get_gpu_info()
    
    return HardwareStatus(
        timestamp=time.time(),
        cpu={
            "percent": cpu_percent,
            "frequency_mhz": cpu_freq.current if cpu_freq else None,
            "cores_logical": cpu_cores,
            "cores_physical": cpu_physical,
        },
        memory={
            "total_gb": round(memory.total / 1024**3, 2),
            "available_gb": round(memory.available / 1024**3, 2),
            "used_gb": round(memory.used / 1024**3, 2),
            "percent_used": memory.percent,
        },
        gpu=gpu_info,
        disk={
            "total_gb": round(disk.total / 1024**3, 2),
            "free_gb": round(disk.free / 1024**3, 2),
            "used_gb": round(disk.used / 1024**3, 2),
            "percent_used": round((disk.used / disk.total) * 100, 1),
        },
    )


@router.websocket("/ws")
async def hardware_websocket(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    Real-time hardware monitoring via WebSocket
    
    Authentication (optional in debug, required in production):
    - Pass JWT token via query parameter: ?token=<jwt_token>
    """
    # Verify authentication (optional in debug mode)
    if not token:
        if settings.debug:
            logger.debug("Hardware WebSocket connection without token (debug mode)")
        else:
            # Require auth in production
            await websocket.close(
                code=1008,  # WS_1008_POLICY_VIOLATION
                reason="Authentication required"
            )
            return
    else:
        try:
            # Validate JWT token
            from app.core.auth import SECRET_KEY, ALGORITHM
            from jose import jwt
            
            # Decode JWT - jwt.decode() is synchronous, never async
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = str(payload.get("sub")) if isinstance(payload, dict) else None
            if not user_id:
                raise ValueError("No user ID in token")
            
            # Load user from database
            db = SessionLocal()
            try:
                uuid_obj = uuid.UUID(user_id)
                user = db.query(User).filter(User.id == uuid_obj).first()
                if user and user.is_active:
                    logger.info(f"Hardware WebSocket authenticated for user: {user.email}")
                else:
                    raise ValueError("User not found or inactive")
            finally:
                db.close()
        except Exception as e:
            if not settings.debug:
                await websocket.close(
                    code=1008,  # WS_1008_POLICY_VIOLATION
                    reason="Invalid authentication token"
                )
                return
            logger.debug(f"Hardware WebSocket auth failed (debug mode): {e}")
    
    await websocket.accept()
    
    try:
        while True:
            hardware_status = await get_hardware_status()
            await websocket.send_json(hardware_status.model_dump())
            await asyncio.sleep(2)  # Update every 2 seconds
    except Exception as e:
        logger.warning(f"Hardware WebSocket error: {e}")
        await websocket.close()
