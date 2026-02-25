"""
Adaptive Quantization - Compatibility Shim
This module has been refactored into the quantization package.
Import from quantization package for new code.
"""

# Backward compatibility - re-export from new package
from .quantization import (
    ModelAnalyzer,
    QuantizationStrategy,
    get_quantization_strategy,
    AdaptiveQuantization,
    get_adaptive_quantization,
)

__all__ = [
    "ModelAnalyzer",
    "QuantizationStrategy",
    "get_quantization_strategy",
    "AdaptiveQuantization",
    "get_adaptive_quantization",
]
