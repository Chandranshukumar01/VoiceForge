"""
Quantization strategies for different formats.
"""

import torch
import torch.nn as nn
from abc import ABC, abstractmethod
from typing import Dict, Any


class QuantizationStrategy(ABC):
    """Base class for quantization strategies"""

    @abstractmethod
    def quantize(self, model: nn.Module) -> nn.Module:
        """Quantize model"""
        pass

    @abstractmethod
    def dequantize(self, model: nn.Module) -> nn.Module:
        """Dequantize model"""
        pass


class FP16Strategy(QuantizationStrategy):
    """FP16 quantization"""

    def quantize(self, model: nn.Module) -> nn.Module:
        return model.half()

    def dequantize(self, model: nn.Module) -> nn.Module:
        return model.float()


class INT8Strategy(QuantizationStrategy):
    """INT8 dynamic quantization"""

    def quantize(self, model: nn.Module) -> nn.Module:
        return torch.quantization.quantize_dynamic(
            model, {nn.Linear}, dtype=torch.qint8
        )

    def dequantize(self, model: nn.Module) -> nn.Module:
        return model.float()


def get_quantization_strategy(format: str) -> QuantizationStrategy:
    """Factory function for quantization strategies"""
    strategies = {
        'fp16': FP16Strategy(),
        'int8': INT8Strategy(),
    }
    return strategies.get(format, FP16Strategy())
