"""
Self-Optimizing System with Bayesian Optimization
Auto-tunes system parameters every 60 seconds
"""

import asyncio
import logging
import time
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetric:
    """System performance metric snapshot"""
    timestamp: float
    latency_ms: float
    throughput_rps: float
    memory_usage_mb: float
    cpu_usage_percent: float
    gpu_usage_percent: Optional[float] = None
    queue_depth: int = 0
    error_rate: float = 0.0


@dataclass
class OptimizationDecision:
    """An optimization decision and its outcome"""
    timestamp: float
    parameter_name: str
    old_value: Any
    new_value: Any
    expected_improvement: float
    actual_improvement: Optional[float] = None
    was_successful: Optional[bool] = None


class MetricsCollector:
    """Collect and aggregate system metrics"""
    
    def __init__(self, window_size: int = 60):
        self.window_size = window_size
        self.metrics_history: deque = deque(maxlen=window_size)
        self.current_metrics: Optional[PerformanceMetric] = None
        
    async def collect(self) -> PerformanceMetric:
        """Collect current system metrics"""
        import psutil
        
        # Memory
        mem = psutil.virtual_memory()
        memory_mb = mem.used / (1024 * 1024)
        
        # CPU
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # GPU (if available)
        gpu_percent = None
        try:
            import torch
            if torch.cuda.is_available():
                gpu_percent = torch.cuda.utilization(0) if hasattr(torch.cuda, 'utilization') else None
        except:
            pass
        
        metric = PerformanceMetric(
            timestamp=time.time(),
            latency_ms=0.0,  # Set by caller
            throughput_rps=0.0,  # Set by caller
            memory_usage_mb=memory_mb,
            cpu_usage_percent=cpu_percent,
            gpu_usage_percent=gpu_percent,
            queue_depth=0,  # Set by caller
            error_rate=0.0,  # Set by caller
        )
        
        self.metrics_history.append(metric)
        self.current_metrics = metric
        
        return metric
    
    def get_averages(self, last_n: int = 10) -> Dict[str, float]:
        """Get averaged metrics over last N samples"""
        if len(self.metrics_history) < last_n:
            last_n = len(self.metrics_history)
        
        recent = list(self.metrics_history)[-last_n:]
        
        return {
            'avg_latency_ms': sum(m.latency_ms for m in recent) / last_n,
            'avg_throughput_rps': sum(m.throughput_rps for m in recent) / last_n,
            'avg_memory_mb': sum(m.memory_usage_mb for m in recent) / last_n,
            'avg_cpu_percent': sum(m.cpu_usage_percent for m in recent) / last_n,
            'avg_gpu_percent': sum(m.gpu_usage_percent or 0 for m in recent) / last_n,
            'avg_queue_depth': sum(m.queue_depth for m in recent) / last_n,
            'avg_error_rate': sum(m.error_rate for m in recent) / last_n,
        }
    
    def detect_trend(self, metric_name: str, window: int = 10) -> str:
        """Detect trend: 'improving', 'degrading', 'stable'"""
        if len(self.metrics_history) < window:
            return 'insufficient_data'
        
        recent = list(self.metrics_history)[-window:]
        values = [getattr(m, metric_name) for m in recent]
        
        # Simple linear regression
        x = np.arange(len(values))
        slope = np.polyfit(x, values, 1)[0]
        
        threshold = 0.1  # Minimum slope to consider
        
        if abs(slope) < threshold:
            return 'stable'
        elif slope < 0:
            return 'improving' if metric_name in ['latency_ms', 'memory_usage_mb', 'error_rate'] else 'degrading'
        else:
            return 'degrading' if metric_name in ['latency_ms', 'memory_usage_mb', 'error_rate'] else 'improving'


class BayesianOptimizer:
    """
    Simple Bayesian-inspired parameter optimizer
    Uses Thompson sampling for exploration/exploitation
    """
    
    def __init__(self):
        self.parameter_history: Dict[str, List[Tuple[Any, float]]] = {}
        self.best_params: Dict[str, Any] = {}
        self.best_score: Dict[str, float] = {}
        
    def suggest_parameter(
        self,
        param_name: str,
        current_value: Any,
        value_range: Tuple[float, float],
        current_performance: float
    ) -> Any:
        """
        Suggest new parameter value using Bayesian approach
        """
        if param_name not in self.parameter_history:
            self.parameter_history[param_name] = []
            self.best_params[param_name] = current_value
            self.best_score[param_name] = current_performance
        
        # Record current
        self.parameter_history[param_name].append((current_value, current_performance))
        
        # Simple strategy: if performance good, stay close
        # If performance bad, explore more aggressively
        min_val, max_val = value_range
        
        if len(self.parameter_history[param_name]) < 5:
            # Exploration phase: random sampling
            return np.random.uniform(min_val, max_val)
        
        # Exploitation with exploration
        recent = self.parameter_history[param_name][-10:]
        
        # Find best recent value
        best_recent = max(recent, key=lambda x: x[1])
        best_val = best_recent[0]
        
        # Explore around best value
        exploration_range = (max_val - min_val) * 0.2  # 20% exploration
        
        new_val = np.random.uniform(
            max(min_val, best_val - exploration_range),
            min(max_val, best_val + exploration_range)
        )
        
        return new_val
    
    def get_best_parameter(self, param_name: str) -> Tuple[Any, float]:
        """Get best known parameter value and score"""
        if param_name not in self.best_params:
            return None, float('-inf')
        return self.best_params[param_name], self.best_score[param_name]


class BottleneckDetector:
    """Detect system bottlenecks"""
    
    def __init__(self):
        self.thresholds = {
            'latency_ms': 100.0,  # 100ms SLA
            'memory_percent': 80.0,
            'cpu_percent': 90.0,
            'queue_depth': 50,
            'error_rate': 0.01,  # 1%
        }
        
    def detect(self, metrics: Dict[str, float]) -> List[Dict[str, Any]]:
        """Detect bottlenecks from metrics"""
        bottlenecks = []
        
        if metrics.get('avg_latency_ms', 0) > self.thresholds['latency_ms']:
            bottlenecks.append({
                'type': 'high_latency',
                'severity': metrics['avg_latency_ms'] / self.thresholds['latency_ms'],
                'value': metrics['avg_latency_ms'],
                'threshold': self.thresholds['latency_ms'],
            })
        
        if metrics.get('avg_cpu_percent', 0) > self.thresholds['cpu_percent']:
            bottlenecks.append({
                'type': 'cpu_saturation',
                'severity': metrics['avg_cpu_percent'] / self.thresholds['cpu_percent'],
                'value': metrics['avg_cpu_percent'],
            })
        
        if metrics.get('avg_memory_mb', 0) > self.thresholds['memory_percent']:
            bottlenecks.append({
                'type': 'memory_pressure',
                'severity': metrics['avg_memory_mb'] / self.thresholds['memory_percent'],
                'value': metrics['avg_memory_mb'],
            })
        
        if metrics.get('avg_queue_depth', 0) > self.thresholds['queue_depth']:
            bottlenecks.append({
                'type': 'queue_buildup',
                'severity': metrics['avg_queue_depth'] / self.thresholds['queue_depth'],
                'value': metrics['avg_queue_depth'],
            })
        
        if metrics.get('avg_error_rate', 0) > self.thresholds['error_rate']:
            bottlenecks.append({
                'type': 'high_error_rate',
                'severity': metrics['avg_error_rate'] / self.thresholds['error_rate'],
                'value': metrics['avg_error_rate'],
            })
        
        return bottlenecks


class AutoOptimizer:
    """
    Self-optimizing system that auto-tunes every 60 seconds
    """
    
    def __init__(
        self,
        optimization_interval: int = 60,
        enable_auto_tune: bool = True
    ):
        self.optimization_interval = optimization_interval
        self.enable_auto_tune = enable_auto_tune
        
        # Components
        self.metrics_collector = MetricsCollector()
        self.bayesian_optimizer = BayesianOptimizer()
        self.bottleneck_detector = BottleneckDetector()
        
        # Optimization history
        self.decision_history: deque = deque(maxlen=100)
        self.optimization_stats = {
            'total_optimizations': 0,
            'successful_optimizations': 0,
            'failed_optimizations': 0,
        }
        
        # Tunable parameters
        self.current_params = {
            'batch_size': 8,
            'cache_size_mb': 2048,
            'worker_threads': 4,
            'prefetch_depth': 2,
            'quantization_bits': 4,
        }
        
        self._running = False
        self._optimizer_task = None
        
        logger.info("🧠 Auto-Optimizer initialized (interval={}s)".format(optimization_interval))
    
    async def start(self):
        """Start the optimization loop"""
        self._running = True
        self._optimizer_task = asyncio.create_task(self._optimization_loop())
        logger.info("Auto-optimizer started")
    
    async def stop(self):
        """Stop the optimizer"""
        self._running = False
        if self._optimizer_task:
            self._optimizer_task.cancel()
            try:
                await self._optimizer_task
            except asyncio.CancelledError:
                pass
        logger.info("Auto-optimizer stopped")
    
    async def _optimization_loop(self):
        """Main optimization loop"""
        while self._running:
            await asyncio.sleep(self.optimization_interval)
            
            try:
                await self._run_optimization_cycle()
            except Exception as e:
                logger.error(f"Optimization cycle error: {e}")
    
    async def _run_optimization_cycle(self):
        """Run one optimization cycle"""
        logger.debug("Running optimization cycle...")
        
        # 1. Collect metrics
        current_metrics = await self.metrics_collector.collect()
        
        # 2. Calculate performance score
        performance_score = self._calculate_performance_score(current_metrics)
        
        # 3. Detect bottlenecks
        avg_metrics = self.metrics_collector.get_averages()
        bottlenecks = self.bottleneck_detector.detect(avg_metrics)
        
        if not bottlenecks:
            logger.debug("No bottlenecks detected")
            return
        
        # 4. Optimize for each bottleneck
        for bottleneck in bottlenecks:
            await self._optimize_bottleneck(bottleneck, performance_score)
        
        self.optimization_stats['total_optimizations'] += len(bottlenecks)
        
        logger.info(f"Optimization cycle complete: {len(bottlenecks)} bottlenecks addressed")
    
    def _calculate_performance_score(self, metrics: PerformanceMetric) -> float:
        """
        Calculate overall performance score
        Higher is better
        """
        # Weighted combination
        weights = {
            'throughput': 0.3,
            'latency': -0.3,  # Lower is better
            'memory': -0.2,   # Lower is better
            'error_rate': -0.2, # Lower is better
        }
        
        # Normalize each metric
        throughput_score = min(metrics.throughput_rps / 100, 1.0)  # Target 100 RPS
        latency_score = max(0, 1 - (metrics.latency_ms / 200))  # Target <200ms
        memory_score = max(0, 1 - (metrics.memory_usage_mb / 4096))  # Target <4GB
        error_score = max(0, 1 - (metrics.error_rate / 0.05))  # Target <5%
        
        score = (
            weights['throughput'] * throughput_score +
            weights['latency'] * latency_score +
            weights['memory'] * memory_score +
            weights['error_rate'] * error_score
        )
        
        return max(0, score)
    
    async def _optimize_bottleneck(self, bottleneck: Dict, current_score: float):
        """Optimize a specific bottleneck"""
        btype = bottleneck['type']
        severity = bottleneck['severity']
        
        logger.info(f"Optimizing bottleneck: {btype} (severity={severity:.2f})")
        
        decision = None
        
        if btype == 'high_latency':
            decision = await self._optimize_latency(current_score)
        elif btype == 'memory_pressure':
            decision = await self._optimize_memory(current_score)
        elif btype == 'cpu_saturation':
            decision = await self._optimize_cpu(current_score)
        elif btype == 'queue_buildup':
            decision = await self._optimize_throughput(current_score)
        elif btype == 'high_error_rate':
            decision = await self._optimize_stability(current_score)
        
        if decision:
            self.decision_history.append(decision)
            logger.info(
                f"Applied optimization: {decision.parameter_name} "
                f"({decision.old_value} -> {decision.new_value})"
            )
    
    async def _optimize_latency(self, current_score: float) -> Optional[OptimizationDecision]:
        """Optimize for latency"""
        # Reduce batch size
        old_batch = self.current_params['batch_size']
        new_batch = max(1, old_batch - 1)
        
        decision = OptimizationDecision(
            timestamp=time.time(),
            parameter_name='batch_size',
            old_value=old_batch,
            new_value=new_batch,
            expected_improvement=0.1,
        )
        
        self.current_params['batch_size'] = new_batch
        return decision
    
    async def _optimize_memory(self, current_score: float) -> Optional[OptimizationDecision]:
        """Optimize for memory"""
        # Reduce cache size
        old_cache = self.current_params['cache_size_mb']
        new_cache = int(old_cache * 0.8)  # 20% reduction
        
        decision = OptimizationDecision(
            timestamp=time.time(),
            parameter_name='cache_size_mb',
            old_value=old_cache,
            new_value=new_cache,
            expected_improvement=0.15,
        )
        
        self.current_params['cache_size_mb'] = new_cache
        return decision
    
    async def _optimize_cpu(self, current_score: float) -> Optional[OptimizationDecision]:
        """Optimize for CPU"""
        # Reduce worker threads
        old_threads = self.current_params['worker_threads']
        new_threads = max(1, old_threads - 1)
        
        decision = OptimizationDecision(
            timestamp=time.time(),
            parameter_name='worker_threads',
            old_value=old_threads,
            new_value=new_threads,
            expected_improvement=0.05,
        )
        
        self.current_params['worker_threads'] = new_threads
        return decision
    
    async def _optimize_throughput(self, current_score: float) -> Optional[OptimizationDecision]:
        """Optimize for throughput"""
        # Increase batch size
        old_batch = self.current_params['batch_size']
        new_batch = old_batch + 2
        
        decision = OptimizationDecision(
            timestamp=time.time(),
            parameter_name='batch_size',
            old_value=old_batch,
            new_value=new_batch,
            expected_improvement=0.2,
        )
        
        self.current_params['batch_size'] = new_batch
        return decision
    
    async def _optimize_stability(self, current_score: float) -> Optional[OptimizationDecision]:
        """Optimize for stability"""
        # Increase quantization precision
        old_bits = self.current_params['quantization_bits']
        new_bits = min(8, old_bits + 1)
        
        decision = OptimizationDecision(
            timestamp=time.time(),
            parameter_name='quantization_bits',
            old_value=old_bits,
            new_value=new_bits,
            expected_improvement=0.1,
        )
        
        self.current_params['quantization_bits'] = new_bits
        return decision
    
    def get_current_params(self) -> Dict[str, Any]:
        """Get current optimized parameters"""
        return self.current_params.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get optimizer statistics"""
        return {
            **self.optimization_stats,
            'current_params': self.current_params,
            'recent_decisions': [
                {
                    'timestamp': d.timestamp,
                    'parameter': d.parameter_name,
                    'change': f"{d.old_value} -> {d.new_value}",
                }
                for d in list(self.decision_history)[-5:]
            ],
            'metrics_trend': {
                metric: self.metrics_collector.detect_trend(metric, 10)
                for metric in ['latency_ms', 'throughput_rps', 'memory_usage_mb']
            },
        }


# Factory function
def create_auto_optimizer(
    optimization_interval: int = 60,
    enable_auto_tune: bool = True
) -> AutoOptimizer:
    """Create auto-optimizer instance"""
    return AutoOptimizer(optimization_interval, enable_auto_tune)


# Singleton
_auto_optimizer: Optional[AutoOptimizer] = None


def get_auto_optimizer() -> AutoOptimizer:
    """Get singleton auto-optimizer"""
    global _auto_optimizer
    if _auto_optimizer is None:
        _auto_optimizer = create_auto_optimizer()
    return _auto_optimizer
