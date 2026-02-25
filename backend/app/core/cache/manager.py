"""
Multi-tier cache manager implementation.
"""

import asyncio
import time
from typing import Dict, Optional, Any
from datetime import datetime
import torch.nn as nn

from .models import CacheTier, CacheEntry
from .tier_ops import TierOperations


class MultiTierCacheManager:
    """
    vLLM-style multi-tier caching for 10x faster model loading
    L1: In-memory LRU cache
    L2: Memory-mapped shared memory
    L3: Distributed cache (Valkey)
    L4: Disk with mmap
    """
    
    def __init__(self, valkey_client=None, cache_dir: str = "./cache"):
        self._l1_cache: Dict[str, CacheEntry] = {}
        self._l1_max_size = 3
        
        # Tier operations
        self._tier_ops = TierOperations(
            cache_dir=cache_dir,
            mmap_dir=f"{cache_dir}/mmap",
            valkey_client=valkey_client
        )
        
        # Performance tracking
        self._hits = {tier: 0 for tier in CacheTier}
        self._misses = {tier: 0 for tier in CacheTier}
        self._predictive_enabled = True
        
        # Model relationship graph for predictive loading (SOTA)
        self._relationships = {
            "whisper-tiny": ["whisper-base", "whisper-small"],
            "whisper-base": ["whisper-small", "whisper-medium"],
            "whisper-small": ["whisper-medium", "whisper-large-v3"],
            "whisper-large-v3-turbo": ["convnext-tiny", "mediapipe-face"],
            "convnext-tiny": ["convnext-small", "mediapipe-hands"],
            "kokoro-22M": ["kokoro-82M"],
        }
    
    async def get_model(self, model_id: str) -> Optional[nn.Module]:
        """Get model from cache with automatic tier promotion"""
        # L1: Check in-memory cache
        if model_id in self._l1_cache:
            entry = self._l1_cache[model_id]
            entry.touch()
            self._hits[CacheTier.L1_IN_MEMORY] += 1
            return entry.data
        
        self._misses[CacheTier.L1_IN_MEMORY] += 1
        
        # L2: Check memory-mapped cache
        model = self._tier_ops.load_from_mmap(model_id, self._l1_cache)
        if model:
            await self._tier_ops.promote_to_l1(model_id, model, self._l1_cache, self._l1_max_size)
            self._hits[CacheTier.L2_SHARED_MEMORY] += 1
            return model
        
        self._misses[CacheTier.L2_SHARED_MEMORY] += 1
        
        # L3: Check distributed cache (Valkey)
        if self._tier_ops.valkey:
            cached = await self._tier_ops.get_from_valkey(model_id)
            if cached:
                import pickle
                model = pickle.loads(cached)
                await self._tier_ops.promote_to_l2(model_id, model)
                await self._tier_ops.promote_to_l1(model_id, model, self._l1_cache, self._l1_max_size)
                self._hits[CacheTier.L3_DISTRIBUTED] += 1
                return model
        
        self._misses[CacheTier.L3_DISTRIBUTED] += 1
        
        # L4: Load from disk with mmap
        model = self._tier_ops.load_from_disk_mmap(model_id)
        if model:
            await self._tier_ops.promote_to_l1(model_id, model, self._l1_cache, self._l1_max_size)
            self._hits[CacheTier.L4_DISK] += 1
            return model
        
        self._misses[CacheTier.L4_DISK] += 1
        return None
    
    async def put_model(self, model_id: str, model: nn.Module, tier: CacheTier = CacheTier.L1_IN_MEMORY):
        """Store model in specified tier"""
        if tier == CacheTier.L1_IN_MEMORY:
            await self._tier_ops.promote_to_l1(model_id, model, self._l1_cache, self._l1_max_size)
        elif tier == CacheTier.L2_SHARED_MEMORY:
            await self._tier_ops.promote_to_l2(model_id, model)
        elif tier == CacheTier.L3_DISTRIBUTED:
            await self._tier_ops.store_in_valkey(model_id, model)
        elif tier == CacheTier.L4_DISK:
            await self._tier_ops.store_on_disk(model_id, model)
    
    async def predictive_preload(self, current_model: str, context: dict = None):
        """Preload likely next models based on context"""
        if not self._predictive_enabled:
            return
        
        related_models = self._relationships.get(current_model, [])
        
        for model_id in related_models:
            if model_id not in self._l1_cache and model_id not in self._tier_ops._l2_handles:
                asyncio.create_task(self._preload(model_id))
    
    async def _preload(self, model_id: str):
        """Preload model to L2 in background"""
        try:
            model = self._tier_ops.load_from_disk_mmap(model_id)
            if model:
                await self._tier_ops.promote_to_l2(model_id, model)
        except Exception as e:
            pass  # Silently fail for predictive loading
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_hits = sum(self._hits.values())
        total_misses = sum(self._misses.values())
        total_requests = total_hits + total_misses
        
        hit_rate = total_hits / total_requests if total_requests > 0 else 0
        
        total_bytes = sum(
            entry.size_bytes for entry in self._l1_cache.values()
        )
        
        return {
            "l1_size": len(self._l1_cache),
            "l2_size": len(self._tier_ops._l2_handles),
            "hit_rate": hit_rate,
            "hits_by_tier": {tier.name: count for tier, count in self._hits.items()},
            "misses_by_tier": {tier.name: count for tier, count in self._misses.items()},
            "memory_usage_mb": total_bytes / (1024 * 1024),
        }
    
    async def cleanup_l1(self):
        """Specifically clear L1 cache to relieve memory pressure"""
        import logging
        logger = logging.getLogger(__name__)
        logger.warning("🚨 Triggering L1 Cache Eviction due to system pressure")
        keys = list(self._l1.keys())
        for key in keys:
            # We don't delete from L2/L4, just free up L1 RAM
            del self._l1[key]
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"💾 L1 Cache cleared. {len(keys)} models evicted from RAM.")

    def cleanup(self):
        """Cleanup all resources"""
        self._tier_ops.cleanup()


# Singleton
_cache_manager: Optional[MultiTierCacheManager] = None


def get_cache_manager(valkey_client=None) -> MultiTierCacheManager:
    """Get singleton cache manager instance"""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = MultiTierCacheManager(valkey_client)
    return _cache_manager


# Backward compatibility
def get_model_cache(valkey_client=None):
    """Backward compatible function name"""
    return get_cache_manager(valkey_client)
