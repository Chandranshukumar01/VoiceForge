"""
Auto-scaling strategies.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class ScalingStrategy(ABC):
    """Base class for scaling strategies"""

    @abstractmethod
    def should_scale_up(self, metrics: Dict[str, Any]) -> bool:
        """Determine if we should scale up"""
        pass

    @abstractmethod
    def should_scale_down(self, metrics: Dict[str, Any]) -> bool:
        """Determine if we should scale down"""
        pass


class ThresholdStrategy(ScalingStrategy):
    """Simple threshold-based scaling"""

    def __init__(self, scale_up_threshold=80, scale_down_threshold=30):
        self.scale_up_threshold = scale_up_threshold
        self.scale_down_threshold = scale_down_threshold

    def should_scale_up(self, metrics: Dict[str, Any]) -> bool:
        cpu = metrics.get('cpu_percent', 0)
        memory = metrics.get('memory_percent', 0)
        return cpu > self.scale_up_threshold or memory > self.scale_up_threshold

    def should_scale_down(self, metrics: Dict[str, Any]) -> bool:
        cpu = metrics.get('cpu_percent', 100)
        memory = metrics.get('memory_percent', 100)
        return cpu < self.scale_down_threshold and memory < self.scale_down_threshold
