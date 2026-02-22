"""
Security middleware for request/response security.
"""

import time
import uuid
from typing import Optional
from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
import logging

from app.core.security.manager import get_security_manager
from app.core.i18n_manager import get_i18n_manager
from app.core.observability import correlation_id_var, get_observability
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class SecurityMiddleware(BaseHTTPMiddleware):
    """Security and request processing middleware using BaseHTTPMiddleware"""
    
    async def dispatch(self, request: Request, call_next):
        """Process incoming request with security checks"""
        start_time = time.time()
        
        # Generate correlation ID
        correlation_id = str(uuid.uuid4())
        correlation_id_var.set(correlation_id)
        
        # Security checks
        security = get_security_manager()
        
        # Rate limiting check
        client_ip = request.client.host if request.client else "unknown"
        if not security.check_rate_limit(f"ip:{client_ip}", max_requests=1000, window_seconds=60):
            logger.warning(f"Rate limit exceeded for {client_ip}")
            return JSONResponse(
                status_code=429,
                content={"error": "Rate limit exceeded"}
            )
        
        # Process request
        response = await call_next(request)
        
        # Add security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['X-Correlation-ID'] = correlation_id
        
        # Log request
        duration = time.time() - start_time
        logger.info(f"{request.method} {request.url.path} - {response.status_code} ({duration:.3f}s)")
        
        return response


def get_security_middleware():
    """Return the SecurityMiddleware class for use in app setup."""
    return SecurityMiddleware


def setup_middleware(app: FastAPI) -> None:
    """Setup all middleware for FastAPI app"""
    from fastapi.middleware.cors import CORSMiddleware
    
    # Get allowed origins from config
    # Parse comma-separated string, filter out empty strings
    origins_str = settings.allowed_origins.strip() if settings.allowed_origins else ""
    allowed_origins = [o.strip() for o in origins_str.split(",") if o.strip()] if origins_str else []
    
    # For development, allow all origins if no explicit config
    # In production, this should be explicitly configured
    if not allowed_origins:
        if settings.debug:
            logger.warning("⚠️ CORS: Using wildcard origins in debug mode. Configure ALLOWED_ORIGINS for production.")
            allowed_origins = ["*"]
        else:
            logger.warning("⚠️ CORS: No allowed origins configured. Defaulting to empty list (no CORS).")
            allowed_origins = []
    
    # Add CORS middleware (only if origins are configured)
    if allowed_origins:
        use_wildcard = "*" in allowed_origins
        app.add_middleware(
            CORSMiddleware,
            allow_origins=allowed_origins,
            allow_credentials=not use_wildcard,  # Can't use credentials with wildcard
            allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            allow_headers=["*"],
        )
        logger.info(f"✅ CORS configured with {len(allowed_origins)} origin(s)")
    
    # Add SecurityMiddleware to request pipeline
    app.add_middleware(SecurityMiddleware)
    
    logger.info("✅ Middleware setup complete")
