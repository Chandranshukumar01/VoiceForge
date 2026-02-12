from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uuid
import time
import logging
from app.core.security_manager import get_security_manager
from app.core.i18n_manager import get_i18n_manager
from app.core.observability import correlation_id_var, get_observability

logger = logging.getLogger(__name__)

def setup_middleware(app: FastAPI):
    """Configure all middlewares for the application"""

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def security_middleware(request: Request, call_next):
        """Apply security checks and correlation IDs"""
        correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4())[:8])
        correlation_id_var.set(correlation_id)
        
        security = get_security_manager()
        for key, value in request.query_params.items():
            result = security.sanitize_input(value, f"query_{key}")
            if not result['allowed']:
                return JSONResponse(
                    status_code=400,
                    content={"error": "Suspicious input detected", "correlation_id": correlation_id}
                )
                
        response = await call_next(request)
        response.headers['X-Correlation-ID'] = correlation_id
        return response

    @app.middleware("http")
    async def i18n_middleware(request: Request, call_next):
        """Auto-detect locale from headers"""
        i18n_mgr = get_i18n_manager()
        accept_lang = request.headers.get('Accept-Language', 'en')
        locale = accept_lang.split(',')[0].split(';')[0].strip()
        i18n_mgr.set_locale(locale)

        response = await call_next(request)
        response.headers['Content-Language'] = i18n_mgr.current_locale
        return response

    @app.middleware("http")
    async def log_request_middleware(request: Request, call_next):
        """Log request details and duration"""
        start_time = time.time()
        obs = get_observability()

        response = await call_next(request)

        process_time = time.time() - start_time
        obs.logger.info({
            "event": "request",
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": round(process_time * 1000, 2)
        })

        return response
