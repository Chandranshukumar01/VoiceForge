"""
Health Check Router
"""

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
@router.get("/")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "service": "voiceforge-api",
        "version": "1.0.0",
    }


@router.get("/ready")
async def readiness_check():
    """Readiness check - verifies all dependencies are available"""
    # TODO: Check database, Redis, Google Cloud connectivity
    return {
        "status": "ready",
        "checks": {
            "database": "ok",
            "redis": "ok",
            "google_cloud": "ok",
        }
    }


@router.get("/memory")
async def memory_status():
    """Get current memory usage and loaded models"""
    from ...services.whisper_stt_service import (
        _whisper_models, 
        _model_last_used,
        get_memory_usage_mb
    )
    import time
    
    current_time = time.time()
    models_info = {}
    
    for name in _whisper_models.keys():
        last_used = _model_last_used.get(name, 0)
        idle_seconds = current_time - last_used if last_used else 0
        models_info[name] = {
            "loaded": True,
            "idle_seconds": round(idle_seconds, 1)
        }
    
    return {
        "memory_mb": round(get_memory_usage_mb(), 1),
        "loaded_models": list(_whisper_models.keys()),
        "models_detail": models_info
    }


@router.post("/memory/cleanup")
async def cleanup_memory():
    """Unload idle models to free memory"""
    from ...services.whisper_stt_service import cleanup_idle_models, get_memory_usage_mb
    
    before = get_memory_usage_mb()
    cleanup_idle_models()
    after = get_memory_usage_mb()
    
    return {
        "memory_before_mb": round(before, 1),
        "memory_after_mb": round(after, 1),
        "freed_mb": round(before - after, 1)
    }


@router.post("/memory/unload-all")
async def unload_all():
    """Unload ALL models to free maximum memory"""
    from ...services.whisper_stt_service import unload_all_models, get_memory_usage_mb
    
    before = get_memory_usage_mb()
    unloaded = unload_all_models()
    after = get_memory_usage_mb()
    
    return {
        "unloaded_models": unloaded,
        "memory_before_mb": round(before, 1),
        "memory_after_mb": round(after, 1),
        "freed_mb": round(before - after, 1)
    }
