from fastapi import Request, status
from fastapi.responses import JSONResponse
from app.core.observability import get_observability
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

async def global_exception_handler(request: Request, exc: Exception):
    obs = get_observability()

    # Log the error
    error_msg = str(exc)
    logger.error(f"Unhandled error: {error_msg}", exc_info=True)

    # Add to observability
    obs.log_security_event(
        event_type="UNHANDLED_EXCEPTION",
        severity="ERROR",
        details={"path": request.url.path, "error": error_msg}
    )

    # Use settings.debug instead of request.app.debug (which doesn't exist)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "An unexpected error occurred",
            "detail": error_msg if settings.debug else "Internal Server Error",
            "correlation_id": getattr(request.state, "correlation_id", "unknown")
        }
    )
