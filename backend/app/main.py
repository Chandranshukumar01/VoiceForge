"""
VoiceForge - FastAPI Main Application
SOTA Universal Edition
"""

import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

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
    
    # Validating secret key
    insecure_defaults = [
        "",
        "your-super-secret-key-change-in-production",
        "7xkQ9mZ2vR8nL4pW6sT3uY5iI8oP1aS9cF2eG5hJ8kL1nM4qR7tU0wX3zA6bC9d",
    ]
    
    if not settings.secret_key or settings.secret_key in insecure_defaults:
        error_msg = (
            "CRITICAL: secret_key must be set via VOICEFORGE_SECRET_KEY environment variable. "
            "Using default/insecure key is not allowed. "
            "Generate a secure key with: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
        )
        if os.getenv("VOICEFORGE_DEV_MODE", "false").lower() == "true":
            logger.warning(f"⚠️ {error_msg}")
            logger.warning("   (Bypassed because VOICEFORGE_DEV_MODE=true is set)")
        else:
            raise RuntimeError(error_msg)
    
    # Warn if key seems too short (less than 32 characters)
    if len(settings.secret_key) < 32:
        logger.warning(
            f"⚠️ Secret key is shorter than recommended (32+ chars). "
            f"Current length: {len(settings.secret_key)}"
        )
    
    # Create database tables and vector extension with retry logic
    # SKIPPED for SQLite (testing)
    vector_extension_created = False
    
    if engine.dialect.name == "sqlite":
        logger.info("ℹ️ SQLite detected, skipping pgvector extension creation")
        vector_extension_created = True
    else:
        max_retries = 3
        for attempt in range(max_retries):
            try:
                with engine.connect() as conn:
                    from sqlalchemy import text
                    conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
                    conn.commit()
                    vector_extension_created = True
                    logger.info("✅ pgvector extension created/verified")
                    break
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries}: Could not create vector extension: {e}")
                if attempt < max_retries - 1:
                    import asyncio
                    await asyncio.sleep(1)
    
    if not vector_extension_created:
        logger.warning("⚠️ pgvector extension not available - semantic search will be disabled")
        logger.warning("   To enable: Install pgvector in PostgreSQL or use SQLite for testing")
        # Don't raise error - allow startup without vector search for local dev
    
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created")
    except Exception as e:
        logger.error(f"❌ Could not create database tables: {e}")
        if engine.dialect.name == "sqlite" and "ARRAY" in str(e).upper():
             logger.warning("   (SQLite does not support ARRAY types natively. Use PostgreSQL for full feature support)")
    
    # Start Autonomous Systems
    try:
        from app.core.optimizer import get_optimizer
        optimizer = get_optimizer()
        await optimizer.start()
        logger.info("🚀 Autonomous Optimization Engines Online")
    except Exception as e:
        logger.warning(f"⚠️ Optimizer not started: {e}")
    
    # Initialize Phase 6 Advanced Optimization Systems
    try:
        from app.core.multi_tier_cache import get_cache_manager
        from app.core.pipeline_dag import get_voiceforge_pipeline
        from app.core.auto_optimizer import get_auto_optimizer
        
        # Initialize multi-tier cache
        cache_manager = get_cache_manager()
        logger.info("🚀 Multi-Tier Cache Manager (L1/L2/L3/L4) initialized")
        
        # Initialize pipeline DAG
        pipeline = get_voiceforge_pipeline()
        await pipeline.start()
        logger.info("🚀 Pipeline DAG with NetworkX initialized")
        
        # Initialize auto-optimizer
        auto_optimizer = get_auto_optimizer()
        await auto_optimizer.start()
        logger.info("🚀 Self-Optimizing System (Bayesian) initialized")
        
    except Exception as e:
        logger.warning(f"⚠️ Advanced optimization systems not started: {e}")
    
    yield
    
    # Shutdown
    try:
        from app.core.async_optimizer import get_async_optimizer
        await get_async_optimizer().close()
    except Exception as e:
        logger.warning(f"⚠️ Error during shutdown: {e}")
    logger.info("🛑 Shutting down...")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
)

# Exception Handlers
app.add_exception_handler(Exception, global_exception_handler)

# Middlewares (includes CORS and SecurityMiddleware)
setup_middleware(app)
# Note: CORS is now configured in setup_middleware() to avoid duplication

# Prometheus Metrics
Instrumentator().instrument(app).expose(app)

# Include Routers
from app.api.routes import (
    health_router, auth_router, stt_router, tts_router,
    transcripts_router, translation_router,
    batch_router, analysis_router, audio_router, cloning_router, sign_router,
    s2s_router, sign_bridge_router, legal_router, hardware_router,
    notify_router, sync_router, presence_router, settings_router,
    notify_router, sync_router, presence_router, settings_router,
    downloads_router, singing_router
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(stt_router, prefix="/api/v1")
app.include_router(tts_router, prefix="/api/v1")
app.include_router(transcripts_router, prefix="/api/v1")

app.include_router(translation_router, prefix="/api/v1")
app.include_router(batch_router, prefix="/api/v1")
app.include_router(analysis_router, prefix="/api/v1")
app.include_router(audio_router, prefix="/api/v1")
app.include_router(cloning_router, prefix="/api/v1")
app.include_router(singing_router, prefix="/api/v1")
app.include_router(sign_router, prefix="/api/v1")
app.include_router(s2s_router, prefix="/api/v1")
app.include_router(sign_bridge_router, prefix="/api/v1")
app.include_router(legal_router, prefix="/api/v1")
app.include_router(hardware_router, prefix="/api/v1")
app.include_router(notify_router, prefix="/api/v1")
app.include_router(sync_router, prefix="/api/v1")
app.include_router(presence_router, prefix="/api/v1")
app.include_router(settings_router, prefix="/api/v1")
app.include_router(downloads_router, prefix="/api/v1")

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
    uvicorn.run("app.main:app", host=settings.api_host, port=settings.api_port, reload=settings.debug)  # Use 2 spaces
