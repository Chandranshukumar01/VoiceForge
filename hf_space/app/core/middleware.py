"""
Middleware - Compatibility Shim
This module has been refactored into the middleware package.
Import from middleware package for new code.
"""

# Backward compatibility - re-export from new package
from .middleware import (
    SecurityMiddleware,
    get_security_middleware,
    I18nMiddleware,
    ObservabilityMiddleware,
)

__all__ = [
    "SecurityMiddleware",
    "get_security_middleware",
    "I18nMiddleware",
    "ObservabilityMiddleware",
]
