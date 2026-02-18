"""
Unit tests for cache core package.
"""

import pytest
import asyncio
from datetime import datetime
from app.core.cache.models import CacheTier, CacheEntry
from app.core.cache.tier_ops import TierOperations
from app.core.cache.manager import MultiTierCacheManager, get_cache_manager


class TestCacheTier:
    """Test CacheTier enum"""
    
    def test_tier_values(self):
        """Test all cache tier values"""
        assert CacheTier.L1_IN_MEMORY.value == "l1"
        assert CacheTier.L2_SHARED_MEMORY.value == "l2"
        assert CacheTier.L3_DISTRIBUTED.value == "l3"
        assert CacheTier.L4_DISK.value == "l4"


class TestCacheEntry:
    """Test CacheEntry model"""
    
    def test_create_entry(self):
        """Test creating cache entry"""
        entry = CacheEntry(
            key="model_123",
            data="test_data",
            tier=CacheTier.L1_IN_MEMORY,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=1,
            size_bytes=1024
        )
        
        assert entry.key == "model_123"
        assert entry.tier == CacheTier.L1_IN_MEMORY
        assert entry.access_count == 1
    
    def test_touch_entry(self):
        """Test touching entry updates access time"""
        entry = CacheEntry(
            key="model_123",
            data="test_data",
            tier=CacheTier.L1_IN_MEMORY,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=1,
            size_bytes=1024
        )
        
        old_accessed = entry.last_accessed
        entry.touch()
        
        assert entry.access_count == 2
        assert entry.last_accessed > old_accessed


class TestTierOperations:
    """Test TierOperations functionality"""
    
    def test_initialization(self):
        """Test tier operations initialization"""
        ops = TierOperations(
            cache_dir="./cache",
            mmap_dir="./cache/mmap",
            valkey_client=None
        )
        
        assert ops._cache_dir == "./cache"
        assert ops._mmap_dir == "./cache/mmap"
    
    @pytest.mark.asyncio
    async def test_get_model_size(self):
        """Test model size calculation"""
        ops = TierOperations("./cache", "./cache/mmap")
        
        # Create simple mock model
        import torch.nn as nn
        model = nn.Linear(10, 5)
        
        size = ops._get_model_size(model)
        assert size > 0


class TestMultiTierCacheManager:
    """Test MultiTierCacheManager functionality"""
    
    def test_initialization(self):
        """Test cache manager initialization"""
        manager = MultiTierCacheManager()
        
        assert manager._l1_max_size == 3
        assert len(manager._hits) == 4  # One for each tier
        assert len(manager._misses) == 4
    
    @pytest.mark.asyncio
    async def test_put_and_get_l1(self):
        """Test L1 cache operations"""
        import torch.nn as nn
        
        manager = MultiTierCacheManager()
        model = nn.Linear(10, 5)
        
        # Put to L1
        await manager.put_model("test_model", model, CacheTier.L1_IN_MEMORY)
        
        # Get from L1
        result = await manager.get_model("test_model")
        assert result is not None
        assert manager._hits[CacheTier.L1_IN_MEMORY] == 1
    
    @pytest.mark.asyncio
    async def test_l1_cache_miss(self):
        """Test L1 cache miss"""
        manager = MultiTierCacheManager()
        
        result = await manager.get_model("nonexistent")
        assert result is None
        assert manager._misses[CacheTier.L1_IN_MEMORY] == 1
    
    def test_get_stats(self):
        """Test cache statistics"""
        manager = MultiTierCacheManager()
        
        stats = manager.get_stats()
        assert "l1_size" in stats
        assert "hit_rate" in stats
        assert "memory_usage_mb" in stats
    
    def test_relationships(self):
        """Test predictive model relationships"""
        manager = MultiTierCacheManager()
        
        assert "whisper-tiny" in manager._relationships
        related = manager._relationships["whisper-tiny"]
        assert "whisper-base" in related


class TestCacheManagerFactory:
    """Test cache manager factory functions"""
    
    def test_get_cache_manager_singleton(self):
        """Test singleton pattern"""
        cm1 = get_cache_manager()
        cm2 = get_cache_manager()
        assert cm1 is cm2
    
    def test_get_model_cache_alias(self):
        """Test backward compatibility alias"""
        from app.core.cache import get_model_cache
        cm1 = get_model_cache()
        cm2 = get_cache_manager()
        assert cm1 is cm2
