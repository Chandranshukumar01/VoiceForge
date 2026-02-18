"""
Tracing - Compatibility Shim
This module has been refactored into the tracing_pkg package.
Import from tracing_pkg for new code.
"""

# Backward compatibility - re-export from new package
from .tracing_pkg import (
    TracingManager,
    TracedService,
    set_correlation_id,
    get_correlation_id,
    get_tracing_manager,
    initialize_tracing,
)

__all__ = [
    "TracingManager",
    "TracedService",
    "set_correlation_id",
    "get_correlation_id",
    "get_tracing_manager",
    "initialize_tracing",
]
