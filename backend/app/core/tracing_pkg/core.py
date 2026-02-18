"""
Core tracing manager implementation.
"""

import logging
from typing import Optional, Dict, Any, Callable
from functools import wraps
from contextlib import contextmanager
import time

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME, SERVICE_VERSION
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor

logger = logging.getLogger(__name__)


class TracingManager:
    """
    Distributed tracing for VoiceForge services
    """
    
    def __init__(self, service_name: str = "voiceforge"):
        self.service_name = service_name
        self.tracer = None
        self.jaeger_endpoint = None
        self._initialized = False
    
    def initialize(self) -> None:
        """Initialize tracing with Jaeger if configured"""
        if self._initialized:
            return
        
        try:
            resource = Resource.create({
                SERVICE_NAME: self.service_name,
                SERVICE_VERSION: "1.0.0",
            })
            
            provider = TracerProvider(resource=resource)
            trace.set_tracer_provider(provider)
            
            # Console exporter for debugging
            console_exporter = ConsoleSpanExporter()
            provider.add_span_processor(BatchSpanProcessor(console_exporter))
            
            # OTLP exporter for Jaeger
            if self.jaeger_endpoint:
                otlp_exporter = OTLPSpanExporter(
                    endpoint=self.jaeger_endpoint,
                    insecure=True
                )
                provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
                logger.info(f"✅ Tracing initialized with Jaeger: {self.jaeger_endpoint}")
            else:
                logger.info("✅ Tracing initialized (console only)")
            
            self.tracer = trace.get_tracer(self.service_name)
            self._initialized = True
            
        except Exception as e:
            logger.warning(f"Failed to initialize tracing: {e}")
            self.tracer = None
    
    def instrument_fastapi(self, app):
        """Instrument FastAPI application"""
        if self._initialized:
            FastAPIInstrumentor.instrument_app(app)
    
    def instrument_sqlalchemy(self, engine):
        """Instrument SQLAlchemy engine"""
        if self._initialized:
            SQLAlchemyInstrumentor().instrument()
    
    def instrument_redis(self):
        """Instrument Redis client"""
        if self._initialized:
            RedisInstrumentor().instrument()
    
    @contextmanager
    def span(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Context manager for creating spans"""
        if self.tracer is None:
            yield None
            return
        
        with self.tracer.start_as_current_span(name) as span:
            if attributes:
                for key, value in attributes.items():
                    span.set_attribute(key, value)
            yield span
    
    def trace_method(self, span_name: Optional[str] = None):
        """Decorator to trace method execution"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                if self.tracer is None:
                    return func(*args, **kwargs)
                
                name = span_name or func.__name__
                with self.tracer.start_as_current_span(name) as span:
                    span.set_attribute("function.name", func.__name__)
                    span.set_attribute("function.module", func.__module__)
                    
                    start_time = time.time()
                    try:
                        result = func(*args, **kwargs)
                        span.set_attribute("success", True)
                        return result
                    except Exception as e:
                        span.set_attribute("success", False)
                        span.set_attribute("error.message", str(e))
                        span.record_exception(e)
                        raise
                    finally:
                        duration_ms = (time.time() - start_time) * 1000
                        span.set_attribute("duration_ms", duration_ms)
            
            # Handle async functions
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                if self.tracer is None:
                    return await func(*args, **kwargs)
                
                name = span_name or func.__name__
                with self.tracer.start_as_current_span(name) as span:
                    span.set_attribute("function.name", func.__name__)
                    span.set_attribute("function.module", func.__module__)
                    span.set_attribute("function.async", True)
                    
                    start_time = time.time()
                    try:
                        result = await func(*args, **kwargs)
                        span.set_attribute("success", True)
                        return result
                    except Exception as e:
                        span.set_attribute("success", False)
                        span.set_attribute("error.message", str(e))
                        span.record_exception(e)
                        raise
                    finally:
                        duration_ms = (time.time() - start_time) * 1000
                        span.set_attribute("duration_ms", duration_ms)
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else wrapper
        return decorator


# Import for async detection
import asyncio


# Singleton instance
_tracing_manager: Optional[TracingManager] = None


def get_tracing_manager() -> TracingManager:
    """Get singleton tracing manager"""
    global _tracing_manager
    if _tracing_manager is None:
        _tracing_manager = TracingManager()
    return _tracing_manager


def initialize_tracing(jaeger_endpoint: Optional[str] = None):
    """Initialize tracing with optional Jaeger endpoint"""
    manager = get_tracing_manager()
    if jaeger_endpoint:
        manager.jaeger_endpoint = jaeger_endpoint
    manager.initialize()
    return manager
