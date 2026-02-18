"""
Optimizer data models and structures.
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from collections import deque
import numpy as np


@dataclass
class PerformanceMetric:
    """Performance metric snapshot"""
    timestamp: float
    latency_ms: float
    throughput_rps: float
    memory_usage_mb: float
    cpu_percent: float
    queue_depth: int
    error_rate: float
    
    @classmethod
    def create(cls, latency_ms: float, throughput_rps: float,
               memory_usage_mb: float, cpu_percent: float,
               queue_depth: int, error_rate: float) -> 'PerformanceMetric':
        """Factory method to create a metric with current timestamp"""
        return cls(
            timestamp=time.time(),
            latency_ms=latency_ms,
            throughput_rps=throughput_rps,
            memory_usage_mb=memory_usage_mb,
            cpu_percent=cpu_percent,
            queue_depth=queue_depth,
            error_rate=error_rate
        )


@dataclass
class OptimizationDecision:
    """Record of an optimization decision"""
    timestamp: float
    parameter_name: str
    old_value: Any
    new_value: Any
    expected_improvement: float = 0.0
    actual_improvement: Optional[float] = None
    success: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'timestamp': self.timestamp,
            'parameter': self.parameter_name,
            'change': f"{self.old_value} -> {self.new_value}",
            'expected': self.expected_improvement,
            'actual': self.actual_improvement,
            'success': self.success,
        }
