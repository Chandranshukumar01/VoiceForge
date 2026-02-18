"""
Performance metrics collection and analysis.
"""

import time
from typing import Dict, List, Any, Optional
from collections import deque
import numpy as np

from .models import PerformanceMetric


class MetricsCollector:
    """Collect and analyze performance metrics"""
    
    def __init__(self, max_history: int = 1000):
        self.metrics_history: deque = deque(maxlen=max_history)
        self.last_collection_time: Optional[float] = None
        
    def record(self, metric: PerformanceMetric) -> None:
        """Record a metric snapshot"""
        self.metrics_history.append(metric)
        self.last_collection_time = time.time()
        
    def get_averages(self, last_n: int = 10) -> Dict[str, float]:
        """Get average metrics over last N samples"""
        if len(self.metrics_history) < last_n:
            last_n = len(self.metrics_history)
            
        if last_n == 0:
            return {
                'avg_latency_ms': 0.0,
                'avg_throughput_rps': 0.0,
                'avg_memory_mb': 0.0,
                'avg_cpu_percent': 0.0,
                'avg_queue_depth': 0,
                'avg_error_rate': 0.0,
            }
        
        recent = list(self.metrics_history)[-last_n:]
        return {
            'avg_latency_ms': sum(m.latency_ms for m in recent) / last_n,
            'avg_throughput_rps': sum(m.throughput_rps for m in recent) / last_n,
            'avg_memory_mb': sum(m.memory_usage_mb for m in recent) / last_n,
            'avg_cpu_percent': sum(m.cpu_percent for m in recent) / last_n,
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
    
    async def collect(self) -> PerformanceMetric:
        """Collect current metrics - to be implemented by subclasses"""
        # This is a placeholder - actual implementation would collect real metrics
        raise NotImplementedError("Subclasses must implement collect()")
