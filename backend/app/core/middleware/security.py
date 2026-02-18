"""
Security middleware for request/response security.
"""

import time
import uuid
from typing import Optional
from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.security.manager import get_security_manager
from app.core.i18n_manager import get_i18n_manager
from app.core.observability import correlation_id_var, get_observability

logger = logging.getLogger(__name__)


class SecurityMiddleware:
    """Security and request processing middleware"""
    
    def __init__(self, app: FastAPI):
        self.app = app
        self.security = get_security_middleware()
        
    @staticmethod
    async def process_request(request: Request, call_next):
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


# Singleton
_security_middleware: Optional[SecurityMiddleware] = None


def get_security_middleware(app: FastAPI = None) -> SecurityMiddleware:
    """Get singleton security middleware"""
    global _security_middleware
    if _security_middleware is None and app is not None:
        _security_middleware = SecurityMiddleware(app)
    return _security_middleware


def setup_middleware(app: FastAPI) -> None:
    """Setup all middleware for FastAPI app"""
    from fastapi.middleware.cors import CORSMiddleware
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Initialize security middleware
    get_security_middleware(app)
    
    logger.info("✅ Middleware setup complete")
