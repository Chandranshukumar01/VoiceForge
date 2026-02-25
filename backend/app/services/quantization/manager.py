"""
Adaptive quantization manager.
"""

import logging
from typing import Optional, Dict, Any
import torch.nn as nn

from .analyzer import ModelAnalyzer
from .strategies import get_quantization_strategy

logger = logging.getLogger(__name__)


class AdaptiveQuantization:
    """
    Auto-selects best quantization format (AWQ/GPTQ/GGUF) based on hardware
    """

    def __init__(self):
        self.analyzer = ModelAnalyzer()
        self.active_models: Dict[str, Any] = {}

    def quantize_model(
        self,
        model: nn.Module,
        hardware: str = 'cuda',
        priority: str = 'speed'
    ) -> nn.Module:
        """Quantize model with adaptive format selection"""

        # Analyze model
        stats = self.analyzer.analyze_model(model)
        recommended_format = self.analyzer.recommend_format(stats, hardware)

        logger.info(f"Quantizing model ({stats['total_params']/1e6:.1f}M params) to {recommended_format}")

        # Get strategy and quantize
        strategy = get_quantization_strategy(recommended_format)
        quantized = strategy.quantize(model)

        # Store reference
        model_id = f"model_{len(self.active_models)}"
        self.active_models[model_id] = {
            'original_stats': stats,
            'format': recommended_format,
            'hardware': hardware,
        }

        return quantized

    def get_recommendation(self, model: nn.Module, hardware: str = 'cuda') -> str:
        """Get quantization recommendation without applying"""
        stats = self.analyzer.analyze_model(model)
        return self.analyzer.recommend_format(stats, hardware)


# Singleton
_quantization: Optional[AdaptiveQuantization] = None


def get_adaptive_quantization() -> AdaptiveQuantization:
    """Get singleton adaptive quantization instance"""
    global _quantization
    if _quantization is None:
        _quantization = AdaptiveQuantization()
    return _quantization
