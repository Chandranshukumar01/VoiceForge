"""
Model analysis for quantization decisions.
"""

import torch
import torch.nn as nn
from typing import Dict, Any


class ModelAnalyzer:
    """Analyze model to determine optimal quantization"""

    def __init__(self):
        self.supported_formats = ['fp16', 'int8', 'int4', 'awq', 'gptq', 'gguf']

    def analyze_model(self, model: nn.Module) -> Dict[str, Any]:
        """Analyze model structure and recommend quantization"""
        stats = {
            'total_params': 0,
            'layer_count': 0,
            'memory_mb': 0,
            'complexity': 'medium',
        }

        for name, param in model.named_parameters():
            stats['total_params'] += param.numel()
            stats['layer_count'] += 1

        stats['memory_mb'] = stats['total_params'] * 4 / (1024 * 1024)  # FP32

        # Determine complexity
        if stats['total_params'] > 1e9:
            stats['complexity'] = 'high'
        elif stats['total_params'] > 1e8:
            stats['complexity'] = 'medium'
        else:
            stats['complexity'] = 'low'

        return stats

    def recommend_format(self, model_stats: Dict[str, Any], hardware: str = 'cuda') -> str:
        """Recommend quantization format based on model and hardware"""
        if hardware == 'cuda':
            if model_stats['complexity'] == 'high':
                return 'awq'  # 4-bit for large models
            elif model_stats['complexity'] == 'medium':
                return 'int8'
            else:
                return 'fp16'
        else:  # CPU
            if model_stats['complexity'] == 'high':
                return 'gguf'  # GGML format for CPU
            else:
                return 'int8'
