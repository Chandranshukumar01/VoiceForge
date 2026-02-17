"""
OpenTelemetry Tracing and Observability
Distributed tracing for VoiceForge services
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
    OpenTelemetry tracing manager for VoiceForge
    Provides distributed tracing across services
    """
    
    def __init__(self, service_name: str = "voiceforge", jaeger_endpoint: Optional[str] = None):
        self.service_name = service_name
        self.jaeger_endpoint = jaeger_endpoint or "http://localhost:4317"
        self.tracer: Optional[trace.Tracer] = None
        self.provider: Optional[TracerProvider] = None
        
    def initialize(self):
        """Initialize OpenTelemetry tracing"""
        try:
            # Create resource
            resource = Resource.create({
                SERVICE_NAME: self.service_name,
                SERVICE_VERSION: "4.0.0",
                "deployment.environment": "production",
            })
            
            # Create provider
            self.provider = TracerProvider(resource=resource)
            trace.set_tracer_provider(self.provider)
            
            # Add OTLP exporter (for Jaeger/Tempo)
            otlp_exporter = OTLPSpanExporter(endpoint=self.jaeger_endpoint, insecure=True)
            span_processor = BatchSpanProcessor(otlp_exporter)
            self.provider.add_span_processor(span_processor)
            
            # Add console exporter for debugging (optional)
            console_exporter = ConsoleSpanExporter()
            self.provider.add_span_processor(BatchSpanProcessor(console_exporter))
            
            # Get tracer
            self.tracer = trace.get_tracer(__name__)
            
            logger.info(f"✅ OpenTelemetry tracing initialized for {self.service_name}")
            
        except Exception as e:
            logger.warning(f"⚠️ Failed to initialize tracing: {e}")
            # Fallback to no-op tracer
            self.tracer = trace.get_tracer(__name__)
    
    def instrument_fastapi(self, app):
        """Instrument FastAPI application"""
        try:
            FastAPIInstrumentor.instrument_app(app)
            logger.info("✅ FastAPI instrumented")
        except Exception as e:
            logger.warning(f"⚠️ Failed to instrument FastAPI: {e}")
    
    def instrument_sqlalchemy(self, engine):
        """Instrument SQLAlchemy database queries"""
        try:
            SQLAlchemyInstrumentor().instrument()
            logger.info("✅ SQLAlchemy instrumented")
        except Exception as e:
            logger.warning(f"⚠️ Failed to instrument SQLAlchemy: {e}")
    
    def instrument_redis(self):
        """Instrument Redis/Valkey operations"""
        try:
            RedisInstrumentor().instrument()
            logger.info("✅ Redis instrumented")
        except Exception as e:
            logger.warning(f"⚠️ Failed to instrument Redis: {e}")
    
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
        from contextlib import nullcontext
        return nullcontext(None)


# Correlation ID management
_correlation_id: Optional[str] = None


def set_correlation_id(correlation_id: str):
    """Set correlation ID for current request"""
    global _correlation_id
    _correlation_id = correlation_id


def get_correlation_id() -> Optional[str]:
    """Get current correlation ID"""
    return _correlation_id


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
