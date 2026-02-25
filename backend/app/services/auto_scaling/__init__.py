"""
Auto-scaling package for dynamic resource management.
"""

from .metrics import MetricsCollector
from .strategies import ScalingStrategy, ThresholdStrategy
from .manager import AutoScaler, get_auto_scaler

__all__ = [
    "MetricsCollector",
    "ScalingStrategy",
    "ThresholdStrategy",
    "AutoScaler",
    "get_auto_scaler",
]
