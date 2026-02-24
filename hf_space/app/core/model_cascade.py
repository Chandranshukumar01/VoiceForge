"""
Model Cascade - Compatibility Shim
This module has been refactored into the model_cascade package.
Import from model_cascade package for new code.
"""

# Backward compatibility - re-export from new package
from .model_cascade import (
    ModelStrategy,
    ModelTier,
    ModelSelector,
    ModelCascadeManager,
    get_model_cascade,
)

__all__ = [
    "ModelStrategy",
    "ModelTier",
    "ModelSelector",
    "ModelCascadeManager",
    "get_model_cascade",
]
