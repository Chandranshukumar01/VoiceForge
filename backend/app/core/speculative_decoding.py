"""
Speculative Decoding - Compatibility Shim
This module has been refactored into the speculative package.
Import from speculative package for new code.
"""

# Backward compatibility - re-export from new package
from .speculative import (
    SpeculativeTokenGenerator,
    DraftModelWrapper,
    TargetModelWrapper,
    SpeculativeDecoder,
    get_speculative_decoder,
)

__all__ = [
    "SpeculativeTokenGenerator",
    "DraftModelWrapper",
    "TargetModelWrapper",
    "SpeculativeDecoder",
    "get_speculative_decoder",
]
