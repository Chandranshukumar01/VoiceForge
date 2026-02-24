"""
i18n middleware for language detection and localization.
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.i18n_manager import get_i18n_manager


class I18nMiddleware(BaseHTTPMiddleware):
    """Middleware for internationalization"""
    
    async def dispatch(self, request: Request, call_next):
        # Detect language from headers
        accept_language = request.headers.get('accept-language', 'en')
        
        # Set locale for request
        i18n = get_i18n_manager()
        locale = i18n.detect_locale(accept_language)
        request.state.locale = locale
        
        response = await call_next(request)
        
        # Add locale info to response
        response.headers['Content-Language'] = locale
        
        return response
