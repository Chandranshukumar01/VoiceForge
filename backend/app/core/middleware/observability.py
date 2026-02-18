"""
Observability middleware for tracing and metrics.
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.observability import get_observability


class ObservabilityMiddleware(BaseHTTPMiddleware):
    """Middleware for observability and tracing"""
    
    async def dispatch(self, request: Request, call_next):
        observability = get_observability()
        
        # Start span
        with observability.span("http_request", {
            "http.method": request.method,
            "http.url": str(request.url),
        }):
            response = await call_next(request)
        
        return response
