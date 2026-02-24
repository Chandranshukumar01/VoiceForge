"""
Correlation ID context management for distributed tracing.
"""

from typing import Optional


# Correlation ID management
_correlation_id: Optional[str] = None


def set_correlation_id(correlation_id: str):
    """Set correlation ID for current request"""
    global _correlation_id
    _correlation_id = correlation_id


def get_correlation_id() -> Optional[str]:
    """Get current correlation ID"""
    return _correlation_id
