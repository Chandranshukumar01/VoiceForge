from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp, Receive, Scope, Send

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request, call_next):
        response = await call_next(request)
        
        # Prevent Clickjacking
        response.headers["X-Frame-Options"] = "DENY"
        
        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # Enable XSS filtering in browser (legacy but good for depth)
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Strict Transport Security (HSTS)
        # Enforce HTTPS. max-age=31536000 is 1 year.
        # includeSubDomains applies to all subdomains.
        # preload allows domain to be included in browser preload lists.
        # NOTE: Only effective if served over HTTPS.
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # Content Security Policy (CSP)
        # Very strict default: only allow content from self.
        # This might need adjustment for Swagger UI (CDN assets) or other resources.
        # For now, we allow 'unsafe-inline' and 'unsafe-eval' for Swagger UI compatibility if needed,
        # but primarily 'self'.
        response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline';"
        
        # Referrer Policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        return response
