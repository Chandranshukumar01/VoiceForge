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

@router.get("/models")
async def get_active_models():
    """Get currently active model information"""
    try:
        from app.services.stt_service import get_stt_service
        from app.services.tts_service import get_tts_service
        from app.services.agent_service import get_agent_service
        from app.core.adaptive import get_adaptive_manager
        
        adaptive = get_adaptive_manager()
        stt_service = get_stt_service()
        tts_service = get_tts_service()
        agent_service = get_agent_service()
        
        # Format STT model name for display
        stt_name = stt_service.model_name or "Not configured"
        if stt_name and stt_name.startswith("whisper-"):
            stt_name = stt_name.replace("whisper-", "").replace("-", " ").title()
            if "large" in stt_name.lower():
                stt_name = "Whisper Large v3"
            elif "base" in stt_name.lower():
                stt_name = "Whisper Base"
            elif "small" in stt_name.lower():
                stt_name = "Whisper Small"
            elif "tiny" in stt_name.lower():
                stt_name = "Whisper Tiny"
        
        # Format LLM model name
        llm_name = agent_service.model or "Not configured"
        if llm_name:
            # Format: llama3.2:3b -> Llama 3.2 3B
            llm_name = llm_name.replace(":", " ").replace(".", ".").title()
            if "llama" in llm_name.lower():
                parts = llm_name.split()
                if len(parts) >= 2:
                    llm_name = f"{parts[0]} {parts[1]} {parts[2].upper() if len(parts) > 2 else ''}".strip()
        
        # Format TTS model name
        tts_name = "Not enabled"
        if tts_service.tier_config.tts_enabled:
            tts_model = tts_service.tier_config.tts_model
            if "kokoro" in tts_model.lower() or "kokoro" in str(tts_service._pipeline).lower():
                tts_name = "Kokoro 82M"
            elif tts_model:
                tts_name = tts_model
        
        return {
            "stt": {
                "name": stt_name,
                "status": "loaded" if stt_service._model is not None else "not_loaded",
                "device": stt_service.device,
                "enabled": stt_service.tier_config.stt_enabled
            },
            "llm": {
                "name": llm_name,
                "status": "available",  # Will check Ollama connectivity
                "model": agent_service.model
            },
            "tts": {
                "name": tts_name,
                "status": "loaded" if tts_service._pipeline and tts_service._pipeline is not False else "not_loaded",
                "enabled": tts_service.tier_config.tts_enabled
            }
        }
    except Exception as e:
        logger.error(f"Error getting active models: {e}", exc_info=True)
        return {
            "stt": {"name": "Error", "status": "error", "error": str(e)},
            "llm": {"name": "Error", "status": "error"},
            "tts": {"name": "Error", "status": "error"}
        }
