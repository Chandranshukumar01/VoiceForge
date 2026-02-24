"""
Adaptive Quantization Manager
Auto-selects best quantization format (AWQ/GPTQ/GGUF) based on hardware
"""

import torch
import psutil
import logging
from app.core.adaptive import get_adaptive_manager

logger = logging.getLogger(__name__)

class QuantizationManager:
    def __init__(self):
        self.adaptive = get_adaptive_manager()
        self.profile = self._select_profile()
        logger.info(f"⚖️ Selected Quantization Profile: {self.profile}")

    def _select_profile(self):
        hp = self.adaptive.hardware_profile
        if hp == "high_end":
            return {"format": "AWQ", "bits": 4, "backend": "vLLM"}
        elif hp == "mid_range":
            return {"format": "GPTQ", "bits": 4, "backend": "AutoGPTQ"}
        else:
            return {"format": "GGUF", "bits": 4, "backend": "llama.cpp"}

    def get_loading_params(self):
        """Returns parameters for model loading based on profile"""
        if self.profile["format"] == "AWQ":
            return {"quantization": "awq", "device_map": "auto"}
        elif self.profile["format"] == "GGUF":
            return {"use_mmap": True, "n_gpu_layers": 0}
        return {"load_in_4bit": True}

_quant_manager = None

def get_quant_manager() -> QuantizationManager:
    global _quant_manager
    if _quant_manager is None:
        _quant_manager = QuantizationManager()
    return _quant_manager
