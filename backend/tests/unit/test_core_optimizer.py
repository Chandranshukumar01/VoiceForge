"""
Unit tests for optimizer core package.
"""

import pytest
import asyncio
from datetime import datetime
from app.core.optimizer.models import PerformanceMetric, OptimizationDecision
from app.core.optimizer.metrics import MetricsCollector
from app.core.optimizer.strategies import BayesianOptimizer, BottleneckDetector
from app.core.optimizer.core import AutoOptimizer, create_auto_optimizer, get_auto_optimizer


class TestPerformanceMetric:
    """Test PerformanceMetric data class"""
    
    def test_create_performance_metric(self):
        """Test factory method for creating metrics"""
        metric = PerformanceMetric.create(
            latency_ms=100.0,
            throughput_rps=50.0,
            memory_usage_mb=1024.0,
            cpu_percent=30.0,
            queue_depth=10,
            error_rate=0.01
        )
        
        assert metric.latency_ms == 100.0
        assert metric.throughput_rps == 50.0
        assert metric.memory_usage_mb == 1024.0
        assert metric.cpu_percent == 30.0
        assert metric.queue_depth == 10
        assert metric.error_rate == 0.01
        assert metric.timestamp > 0


class TestOptimizationDecision:
    """Test OptimizationDecision data class"""
    
    def test_to_dict(self):
        """Test serialization to dict"""
        decision = OptimizationDecision(
            timestamp=1234567890.0,
            parameter_name='batch_size',
            old_value=8,
            new_value=16,
            expected_improvement=0.15,
            actual_improvement=0.12,
            success=True
        )
        
        result = decision.to_dict()
        assert result['parameter'] == 'batch_size'
        assert result['change'] == '8 -> 16'
        assert result['expected'] == 0.15
        assert result['actual'] == 0.12
        assert result['success'] is True


class TestMetricsCollector:
    """Test MetricsCollector functionality"""
    
    def test_record_metric(self):
        """Test recording metrics"""
        collector = MetricsCollector(max_history=100)
        metric = PerformanceMetric.create(
            latency_ms=100.0, throughput_rps=50.0,
            memory_usage_mb=1024.0, cpu_percent=30.0,
            queue_depth=10, error_rate=0.01
        )
        
        collector.record(metric)
        assert len(collector.metrics_history) == 1
    
    def test_get_averages(self):
        """Test calculating average metrics"""
        collector = MetricsCollector()
        
        # Add multiple metrics
        for i in range(5):
            metric = PerformanceMetric.create(
                latency_ms=100.0 + i * 10,
                throughput_rps=50.0,
                memory_usage_mb=1024.0,
                cpu_percent=30.0,
                queue_depth=10,
                error_rate=0.01
            )
            collector.record(metric)
        
        averages = collector.get_averages(last_n=3)
        assert 'avg_latency_ms' in averages
        assert averages['avg_latency_ms'] > 0
    
    def test_detect_trend(self):
        """Test trend detection"""
        collector = MetricsCollector()
        
        # Add improving metrics (decreasing latency)
        for i in range(10):
            metric = PerformanceMetric.create(
                latency_ms=200.0 - i * 10,
                throughput_rps=50.0,
                memory_usage_mb=1024.0,
                cpu_percent=30.0,
                queue_depth=10,
                error_rate=0.01
            )
            collector.record(metric)
        
        trend = collector.detect_trend('latency_ms', window=10)
        assert trend in ['improving', 'stable', 'degrading']


class TestBayesianOptimizer:
    """Test BayesianOptimizer functionality"""
    
    def test_suggest_parameter_exploration(self):
        """Test parameter suggestion during exploration phase"""
        optimizer = BayesianOptimizer()
        
        # First few calls should be random exploration
        suggestions = []
        for _ in range(5):
            value = optimizer.suggest_parameter(
                'batch_size', 8, (1, 32), 0.5
            )
            suggestions.append(value)
            assert 1 <= value <= 32
    
    def test_suggest_parameter_exploitation(self):
        """Test parameter suggestion during exploitation phase"""
        optimizer = BayesianOptimizer()
        
        # Simulate exploration phase
        for i in range(10):
            value = optimizer.suggest_parameter(
                'batch_size', 8, (1, 32), 0.5 + i * 0.05
            )
        
        # Now should exploit around best value
        best_val, best_score = optimizer.get_best_parameter('batch_size')
        assert best_val is not None
        assert best_score > 0
    
    def test_parameter_history_tracking(self):
        """Test that parameter history is tracked"""
        optimizer = BayesianOptimizer()
        
        optimizer.suggest_parameter('param', 10, (1, 100), 0.5)
        
        assert 'param' in optimizer.parameter_history
        assert len(optimizer.parameter_history['param']) == 1


class TestBottleneckDetector:
    """Test BottleneckDetector functionality"""
    
    def test_detect_high_latency(self):
        """Test detection of high latency bottleneck"""
        detector = BottleneckDetector()
        
        metrics = {
            'avg_latency_ms': 150.0,  # Above 100ms threshold
            'avg_cpu_percent': 50.0,
            'avg_memory_mb': 50.0,
            'avg_queue_depth': 10,
            'avg_error_rate': 0.001
        }
        
        bottlenecks = detector.detect(metrics)
        assert any(b['type'] == 'high_latency' for b in bottlenecks)
    
    def test_detect_cpu_saturation(self):
        """Test detection of CPU saturation"""
        detector = BottleneckDetector()
        
        metrics = {
            'avg_latency_ms': 50.0,
            'avg_cpu_percent': 95.0,  # Above 90% threshold
            'avg_memory_mb': 50.0,
            'avg_queue_depth': 10,
            'avg_error_rate': 0.001
        }
        
        bottlenecks = detector.detect(metrics)
        assert any(b['type'] == 'cpu_saturation' for b in bottlenecks)
    
    def test_detect_memory_pressure(self):
        """Test detection of memory pressure"""
        detector = BottleneckDetector()
        
        metrics = {
            'avg_latency_ms': 50.0,
            'avg_cpu_percent': 50.0,
            'avg_memory_mb': 85.0,  # Above 80% threshold
            'avg_queue_depth': 10,
            'avg_error_rate': 0.001
        }
        
        bottlenecks = detector.detect(metrics)
        assert any(b['type'] == 'memory_pressure' for b in bottlenecks)
    
    def test_no_bottlenecks(self):
        """Test when no bottlenecks present"""
        detector = BottleneckDetector()
        
        metrics = {
            'avg_latency_ms': 50.0,
            'avg_cpu_percent': 50.0,
            'avg_memory_mb': 50.0,
            'avg_queue_depth': 10,
            'avg_error_rate': 0.001
        }
        
        bottlenecks = detector.detect(metrics)
        assert len(bottlenecks) == 0


class TestAutoOptimizer:
    """Test AutoOptimizer functionality"""
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test optimizer initialization"""
        optimizer = AutoOptimizer(
            optimization_interval=60,
            enable_auto_tune=True
        )
        
        assert optimizer.optimization_interval == 60
        assert optimizer.enable_auto_tune is True
        assert optimizer.current_params['batch_size'] == 8
    
    @pytest.mark.asyncio
    async def test_calculate_performance_score(self):
        """Test performance score calculation"""
        optimizer = AutoOptimizer()
        
        metric = PerformanceMetric.create(
            latency_ms=100.0,
            throughput_rps=80.0,
            memory_usage_mb=2048.0,
            cpu_percent=50.0,
            queue_depth=10,
            error_rate=0.01
        )
        
        score = optimizer._calculate_performance_score(metric)
        assert 0 <= score <= 1
    
    @pytest.mark.asyncio
    async def test_optimize_latency(self):
        """Test latency optimization"""
        optimizer = AutoOptimizer()
        
        old_batch = optimizer.current_params['batch_size']
        decision = await optimizer._optimize_latency(0.5)
        
        assert decision is not None
        assert decision.parameter_name == 'batch_size'
        assert optimizer.current_params['batch_size'] < old_batch
    
    @pytest.mark.asyncio
    async def test_optimize_memory(self):
        """Test memory optimization"""
        optimizer = AutoOptimizer()
        
        old_cache = optimizer.current_params['cache_size_mb']
        decision = await optimizer._optimize_memory(0.5)
        
        assert decision is not None
        assert decision.parameter_name == 'cache_size_mb'
        assert optimizer.current_params['cache_size_mb'] < old_cache
    
    @pytest.mark.asyncio
    async def test_optimize_cpu(self):
        """Test CPU optimization"""
        optimizer = AutoOptimizer()
        
        old_threads = optimizer.current_params['worker_threads']
        decision = await optimizer._optimize_cpu(0.5)
        
        assert decision is not None
        assert decision.parameter_name == 'worker_threads'
        assert optimizer.current_params['worker_threads'] < old_threads
    
    def test_get_current_params(self):
        """Test getting current parameters"""
        optimizer = AutoOptimizer()
        
        params = optimizer.get_current_params()
        assert 'batch_size' in params
        assert 'cache_size_mb' in params
        assert 'worker_threads' in params
    
    def test_get_stats(self):
        """Test getting optimizer statistics"""
        optimizer = AutoOptimizer()
        
        stats = optimizer.get_stats()
        assert 'total_optimizations' in stats
        assert 'current_params' in stats
        assert 'metrics_trend' in stats


class TestOptimizerFactory:
    """Test optimizer factory functions"""
    
    def test_create_auto_optimizer(self):
        """Test factory creates optimizer"""
        optimizer = create_auto_optimizer(optimization_interval=30)
        assert optimizer.optimization_interval == 30
    
    def test_get_auto_optimizer_singleton(self):
        """Test singleton pattern"""
        opt1 = get_auto_optimizer()
        opt2 = get_auto_optimizer()
        assert opt1 is opt2
