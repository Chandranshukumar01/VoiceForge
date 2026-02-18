"""
Unit tests for tracing core package.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock
from app.core.tracing_pkg.core import TracingManager, get_tracing_manager, initialize_tracing
from app.core.tracing_pkg.mixin import TracedService
from app.core.tracing_pkg.context import set_correlation_id, get_correlation_id


class TestTracingManager:
    """Test TracingManager functionality"""
    
    def test_initialization(self):
        """Test tracer initialization"""
        tracer = TracingManager(service_name="test-service")
        assert tracer.service_name == "test-service"
        assert tracer._initialized is False
    
    def test_initialize_without_jaeger(self):
        """Test initialization without Jaeger endpoint"""
        tracer = TracingManager()
        tracer.initialize()
        
        assert tracer._initialized is True
        assert tracer.tracer is not None
    
    def test_initialize_with_jaeger(self):
        """Test initialization with Jaeger endpoint"""
        tracer = TracingManager()
        tracer.jaeger_endpoint = "http://localhost:4317"
        tracer.initialize()
        
        assert tracer._initialized is True
    
    def test_initialize_idempotent(self):
        """Test initialization is idempotent"""
        tracer = TracingManager()
        tracer.initialize()
        first_tracer = tracer.tracer
        
        tracer.initialize()  # Second call
        assert tracer.tracer is first_tracer  # Same instance
    
    def test_span_context_manager(self):
        """Test span context manager"""
        tracer = TracingManager()
        tracer.initialize()
        
        with tracer.span("test-operation", {"key": "value"}) as span:
            # If tracer is initialized, span should exist
            pass  # Context manager should complete without error


class TestTracedService:
    """Test TracedService mixin"""
    
    def test_initialization(self):
        """Test traced service initialization"""
        service = TracedService()
        assert service._tracer is None
    
    def test_set_tracer(self):
        """Test setting tracer"""
        service = TracedService()
        tracer = TracingManager()
        
        service.set_tracer(tracer)
        assert service._tracer is tracer
    
    def test_trace_span_without_tracer(self):
        """Test span without tracer"""
        service = TracedService()
        
        with service.trace_span("test", {"attr": "value"}) as span:
            assert span is None  # No-op when no tracer set


class TestCorrelationId:
    """Test correlation ID management"""
    
    def test_set_correlation_id(self):
        """Test setting correlation ID"""
        set_correlation_id("test-correlation-id")
        assert get_correlation_id() == "test-correlation-id"
    
    def test_get_correlation_id_default(self):
        """Test getting correlation ID when not set"""
        # Reset first
        set_correlation_id("")
        result = get_correlation_id()
        # Should handle empty string gracefully
        assert result == ""
    
    def test_correlation_id_persistence(self):
        """Test correlation ID persists across calls"""
        set_correlation_id("persistent-id")
        
        # Multiple gets should return same value
        assert get_correlation_id() == "persistent-id"
        assert get_correlation_id() == "persistent-id"


class TestTracingManagerFactory:
    """Test tracing manager factory functions"""
    
    def test_get_tracing_manager_singleton(self):
        """Test singleton pattern"""
        tm1 = get_tracing_manager()
        tm2 = get_tracing_manager()
        assert tm1 is tm2
    
    def test_initialize_tracing(self):
        """Test initialize_tracing function"""
        tracer = initialize_tracing(jaeger_endpoint="http://test:4317")
        assert isinstance(tracer, TracingManager)
        assert tracer.jaeger_endpoint == "http://test:4317"
        assert tracer._initialized is True


class TestTracingIntegration:
    """Integration tests for tracing"""
    
    def test_traced_service_with_tracer(self):
        """Test traced service with actual tracer"""
        tracer = TracingManager()
        tracer.initialize()
        
        service = TracedService()
        service.set_tracer(tracer)
        
        # Should be able to create spans
        with service.trace_span("operation", {}) as span:
            pass  # Should complete successfully
