"""
Traced service mixin for adding tracing to services.
"""

from typing import Optional, Dict, Any
from contextlib import nullcontext

from .core import TracingManager


class TracedService:
    """Mixin for services that support tracing"""
    
    def __init__(self):
        self._tracer: Optional[TracingManager] = None
    
    def set_tracer(self, tracer: TracingManager):
        """Set the tracer for this service"""
        self._tracer = tracer
    
    def trace_span(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Get span context manager"""
        if self._tracer:
            return self._tracer.span(name, attributes)
        
        # Return no-op context manager
        return nullcontext(None)
