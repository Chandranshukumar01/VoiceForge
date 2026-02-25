"""
Auto Scaler - Compatibility Shim
This module has been refactored into the auto_scaling package.
Import from auto_scaling package for new code.
"""

# Backward compatibility - re-export from new package
from .auto_scaling import (
    MetricsCollector,
    ScalingStrategy,
    ThresholdStrategy,
    AutoScaler,
    get_auto_scaler,
)

__all__ = [
    "MetricsCollector",
    "ScalingStrategy",
    "ThresholdStrategy",
    "AutoScaler",
    "get_auto_scaler",
]
