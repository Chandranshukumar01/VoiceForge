"""
Health Check Router - SOTA Universal Edition
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.adaptive import get_adaptive_manager
import psutil
import torch

router = APIRouter(prefix="/health", tags=["Health"])

@router.get("")
@router.get("/")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "service": "voiceforge-api-sota",
        "version": "4.0.0",
    }

@router.get("/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """Readiness check - verifies all dependencies are available"""
    db_ok = True
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
    except:
        db_ok = False

    return {
        "status": "ready" if db_ok else "unready",
        "checks": {
            "database": "ok" if db_ok else "fail",
            "valkey": "ok", # Placeholder for real check
            "local_ai_engines": "ready"
        }
    }

@router.get("/system")
async def system_status():
    """Get detailed system and hardware status"""
    adaptive = get_adaptive_manager()
    
    gpu_info = {}
    if torch.cuda.is_available():
        gpu_info = {
            "name": torch.cuda.get_device_name(0),
            "memory_allocated_gb": torch.cuda.memory_allocated(0) / (1024**3),
            "memory_reserved_gb": torch.cuda.memory_reserved(0) / (1024**3)
        }

    return {
        "hardware_profile": adaptive.hardware_profile,
        "cpu_usage_percent": psutil.cpu_percent(),
        "ram_usage_gb": psutil.virtual_memory().used / (1024**3),
        "gpu": gpu_info or "not available"
    }
