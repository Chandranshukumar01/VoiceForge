"""
Multi-tier Cache - Compatibility Shim
This module has been refactored into the cache package.
Import from cache package for new code.
"""

# Backward compatibility - re-export from new package
from .cache import (
    CacheTier,
    CacheEntry,
    TierOperations,
    MultiTierCacheManager,
    get_cache_manager,
    get_model_cache,
)

__all__ = [
    "CacheTier",
    "CacheEntry",
    "TierOperations",
    "MultiTierCacheManager",
    "get_cache_manager",
    "get_model_cache",
]
