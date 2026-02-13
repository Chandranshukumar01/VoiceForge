"""
Health Check Router - SOTA Universal Edition
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.adaptive import get_adaptive_manager
from app.core.config import get_settings
from redis import Redis
from redis.exceptions import ConnectionError as RedisConnectionError
import psutil
import torch
import logging

logger = logging.getLogger(__name__)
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
    settings = get_settings()
    
    # Check database
    db_ok = False
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
    
    # Check Redis/Valkey
    redis_ok = False
    try:
        redis_client = Redis.from_url(settings.redis_url, socket_connect_timeout=2)
        redis_client.ping()
        redis_ok = True
    except RedisConnectionError:
        logger.error("Redis health check failed: Connection refused")
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")

    # All checks passed?
    all_ok = db_ok and redis_ok

    return {
        "status": "ready" if all_ok else "unready",
        "checks": {
            "database": "ok" if db_ok else "fail",
            "valkey_redis": "ok" if redis_ok else "fail",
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

@router.get("/live")
async def liveness_check():
    """Liveness check - confirms the application is running"""
    import time
    return {
        "status": "alive",
        "timestamp": time.time()
    }
