"""
Cache tier operations for L1-L4 tiers.
"""

import asyncio
import mmap
import pickle
import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import torch
import torch.nn as nn

from .models import CacheTier, CacheEntry


class TierOperations:
    """Operations for individual cache tiers"""
    
    def __init__(self, cache_dir: str, mmap_dir: str, valkey_client=None):
        self._cache_dir = cache_dir
        self._mmap_dir = mmap_dir
        self.valkey = valkey_client
        self._disk_cache: Dict[str, str] = {}
        self._l2_handles: Dict[str, Any] = {}
    
    async def promote_to_l1(self, model_id: str, model: nn.Module, l1_cache: dict, max_size: int) -> CacheEntry:
        """Promote model to L1 (in-memory)"""
        # Evict oldest if at capacity
        while len(l1_cache) >= max_size:
            await self._evict_oldest_l1(l1_cache)
        
        entry = CacheEntry(
            key=model_id,
            data=model,
            tier=CacheTier.L1_IN_MEMORY,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=1,
            size_bytes=self._get_model_size(model)
        )
        l1_cache[model_id] = entry
        return entry
    
    async def promote_to_l2(self, model_id: str, model: nn.Module) -> None:
        """Promote model to L2 (memory-mapped)"""
        import os
        mmap_path = f"{self._mmap_dir}/{model_id}.gguf"
        
        # Save model state for mmap
        state_dict = model.state_dict()
        torch.save(state_dict, mmap_path)
        
        # Create mmap handle
        with open(mmap_path, 'rb') as f:
            mmapped = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            self._l2_handles[model_id] = mmapped
    
    async def store_on_disk(self, model_id: str, model: nn.Module) -> None:
        """Store model on disk for L4 caching"""
        import os
        disk_path = f"{self._cache_dir}/{model_id}.pt"
        torch.save(model.state_dict(), disk_path)
        self._disk_cache[model_id] = disk_path
    
    async def store_in_valkey(self, model_id: str, model: nn.Module, ttl: int = 3600) -> None:
        """Store model in Valkey (L3)"""
        if not self.valkey:
            return
        
        serialized = pickle.dumps(model.state_dict())
        await self.valkey.set(f"model:{model_id}", serialized, ex=ttl)
    
    async def get_from_valkey(self, model_id: str) -> Optional[bytes]:
        """Retrieve from Valkey"""
        if not self.valkey:
            return None
        return await self.valkey.get(f"model:{model_id}")
    
    def load_from_disk_mmap(self, model_id: str) -> Optional[nn.Module]:
        """Load from disk using mmap for zero-copy access"""
        disk_path = self._disk_cache.get(model_id)
        if not disk_path:
            return None
        
        try:
            with open(disk_path, 'rb') as f:
                mmapped = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
                model_data = torch.load(mmapped, map_location='cpu')
                return model_data
        except Exception as e:
            print(f"Failed to load from disk: {e}")
            return None
    
    def load_from_mmap(self, model_id: str, l1_cache: dict) -> Optional[nn.Module]:
        """Load model from memory-mapped file"""
        # Return cached model from L1 if available
        if model_id in l1_cache:
            return l1_cache[model_id].data
        
        mmap_path = f"{self._mmap_dir}/{model_id}.gguf"
        try:
            state_dict = torch.load(mmap_path, map_location='cpu')
            return state_dict
        except (FileNotFoundError, OSError):
            return None
    
    async def _evict_oldest_l1(self, l1_cache: dict) -> None:
        """Evict least recently used model from L1"""
        if not l1_cache:
            return
        
        from datetime import datetime
        oldest = min(l1_cache.items(), key=lambda x: x[1].last_accessed)
        model_id, entry = oldest
        
        # Move to L2 before eviction
        await self.promote_to_l2(model_id, entry.data)
        del l1_cache[model_id]
    
    def _get_model_size(self, model: nn.Module) -> int:
        """Calculate model size in bytes"""
        return sum(p.numel() * p.element_size() for p in model.parameters())
    
    def cleanup(self):
        """Cleanup resources"""
        for handle in self._l2_handles.values():
            try:
                handle.close()
            except Exception:
                pass
        self._l2_handles.clear()
