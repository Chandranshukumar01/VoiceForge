"""
Speculative decoding package for 2.8x TTS/LLM speedup.
"""

from .token_generator import SpeculativeTokenGenerator
from .model_wrapper import DraftModelWrapper, TargetModelWrapper
from .manager import SpeculativeDecoder, get_speculative_decoder

__all__ = [
    "SpeculativeTokenGenerator",
    "DraftModelWrapper", 
    "TargetModelWrapper",
    "SpeculativeDecoder",
    "get_speculative_decoder",
]
