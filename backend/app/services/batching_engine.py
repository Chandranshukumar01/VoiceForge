"""
Batching Engine - Compatibility Shim
This module has been refactored into the batching package.
Import from batching package for new code.
"""

# Backward compatibility - re-export from new package
from .batching import (
    BatchQueue,
    BatchProcessor,
    BatchingEngine,
    get_batching_engine,
)

__all__ = [
    "BatchQueue",
    "BatchProcessor",
    "BatchingEngine",
    "get_batching_engine",
]
