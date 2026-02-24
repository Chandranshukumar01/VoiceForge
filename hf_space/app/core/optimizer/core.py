"""
Core auto-optimizer implementation.
"""

import asyncio
import time
import logging
from typing import Dict, Any, Optional
from collections import deque

from .models import PerformanceMetric, OptimizationDecision
from .metrics import MetricsCollector
from .strategies import BayesianOptimizer, BottleneckDetector

logger = logging.getLogger(__name__)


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
