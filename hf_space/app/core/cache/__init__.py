"""
Multi-tier cache package for model caching.
"""

from .models import CacheTier, CacheEntry
from .tier_ops import TierOperations
from .manager import MultiTierCacheManager, get_cache_manager

get_model_cache = get_cache_manager

__all__ = [
    "CacheTier",
    "CacheEntry", 
    "TierOperations",
    "MultiTierCacheManager",
    "get_cache_manager",
]
