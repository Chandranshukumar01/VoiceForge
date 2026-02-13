"""
VoiceForge - FastAPI Main Application
SOTA Universal Edition
"""

import logging
import os
import torch.serialization
from contextlib import asynccontextmanager
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

# PyTorch security workaround
os.environ["TORCH_FORCE_WEIGHTS_ONLY_LOAD"] = "0"
try:
    torch.serialization.add_safe_globals([dict])
except:
    pass

from app.core.config import get_settings
from app.db.session import engine, Base
from app.core.adaptive import get_adaptive_manager
from app.core.exceptions import global_exception_handler
from app.core.middleware import setup_middleware

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    logger.info(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    
    # Create database tables and vector extension
    with engine.connect() as conn:
        from sqlalchemy import text
        try:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            conn.commit()
        except Exception as e:
            logger.warning(f"Could not create vector extension: {e}")

    Base.metadata.create_all(bind=engine)
    
    # Start Autonomous Systems
    from app.core.optimizer import get_optimizer
    optimizer = get_optimizer()
    await optimizer.start()

    logger.info("🚀 Autonomous Optimization Engines Online")
    
    yield
    
    # Shutdown
    from app.core.async_optimizer import get_async_optimizer
    await get_async_optimizer().close()
    logger.info("🛑 Shutting down...")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
)

# Exception Handlers
app.add_exception_handler(Exception, global_exception_handler)

# Middlewares
setup_middleware(app)

# Prometheus Metrics
Instrumentator().instrument(app).expose(app)

# Include Routers
from app.api.routes import (
    health_router, auth_router, stt_router, tts_router,
    transcripts_router, ws_router, translation_router,
    batch_router, analysis_router, audio_router,
    cloning_router, sign_router, s2s_router,
    sign_bridge_router, legal_router
)

app.include_router(health_router)
app.include_router(auth_router, prefix="/api/v1")
app.include_router(stt_router, prefix="/api/v1")
app.include_router(tts_router, prefix="/api/v1")
app.include_router(transcripts_router, prefix="/api/v1")
app.include_router(ws_router, prefix="/api/v1")
app.include_router(translation_router, prefix="/api/v1")
app.include_router(batch_router, prefix="/api/v1")
app.include_router(analysis_router, prefix="/api/v1")
app.include_router(audio_router, prefix="/api/v1")
app.include_router(cloning_router, prefix="/api/v1")
app.include_router(sign_router, prefix="/api/v1")
app.include_router(s2s_router, prefix="/api/v1")
app.include_router(sign_bridge_router, prefix="/api/v1")
app.include_router(legal_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "hardware_profile": get_adaptive_manager().hardware_profile,
        "status": "online"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.api_host, port=settings.api_port, reload=settings.debug)
