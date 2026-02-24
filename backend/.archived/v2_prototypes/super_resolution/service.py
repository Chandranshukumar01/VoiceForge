"""
Super resolution service implementation.
"""

import logging
from typing import Optional
import numpy as np

from .upscaler import AudioUpscaler
from .enhancer import AudioEnhancer

logger = logging.getLogger(__name__)


class SuperResolutionService:
    """
    BAE-Net for 16kHz → 48kHz audio super-resolution
    """
    
    def __init__(self):
        self.upscaler = AudioUpscaler(scale_factor=3)
        self.enhancer = AudioEnhancer()
    
    async def upscale_audio(self, audio: np.ndarray, input_sr: int = 16000, target_sr: int = 48000) -> np.ndarray:
        """Upscale audio to target sample rate with enhancement"""
        logger.info(f"Upscaling audio: {input_sr}Hz → {target_sr}Hz")
        
        # Upscale
        upscaled = self.upscaler.upscale(audio, input_sr, target_sr)
        
        # Enhance
        enhanced = self.enhancer.enhance(upscaled)
        
        return enhanced
    
    def get_supported_rates(self):
        """Get supported input/output sample rates"""
        return {
            'input': [8000, 16000, 22050, 44100],
            'output': [16000, 22050, 44100, 48000],
        }


# Singleton
_service: Optional[SuperResolutionService] = None


def get_super_resolution_service() -> SuperResolutionService:
    """Get singleton super resolution service"""
    global _service
    if _service is None:
        _service = SuperResolutionService()
    return _service
