import json
import hashlib
import logging
import os
from typing import Optional, Any
from functools import lru_cache

from ..core.config import get_settings

logger = logging.getLogger(__name__)

class CacheService:
    def __init__(self):
        settings = get_settings()
        self.default_ttl = 3600 # 1 hour
        self.redis = None
        self.disk_cache = None
        
        # 1. Initialize DiskCache (L1 - Local Persistent)
        try:
            import diskcache
            cache_dir = os.path.join(os.getcwd(), "cache_data")
            # size_limit = 1GB by default
            self.disk_cache = diskcache.Cache(cache_dir, size_limit=10**9)
            logger.info(f"💾 DiskCache initialized at {cache_dir} (Limit: 1GB)")
        except Exception as e:
            logger.error(f"❌ DiskCache init failed: {e}")

        # 2. Initialize Redis (L2 - Shared/Valkey)
        try:
            import redis
            self.redis = redis.from_url(settings.redis_url, decode_responses=False)
            self.redis.ping()
            logger.info("✅ Redis Cache connected")
        except (ImportError, Exception) as e:
            logger.warning(f"⚠️ Redis unavailable or not installed: {e}")
            self.redis = None

    def get(self, key: str) -> Optional[bytes]:
        """Get raw bytes from cache (attempts Redis then DiskCache)"""
        # Try Redis First (L2 Shared)
        if self.redis:
            try:
                val = self.redis.get(key)
                if val: return val
            except Exception as e:
                logger.warning(f"Redis get failed, falling back to disk: {e}")

        # Try DiskCache (L1 Local)
        if self.disk_cache:
            try:
                return self.disk_cache.get(key)
            except Exception as e:
                logger.error(f"DiskCache get failed: {e}")
        
        return None

    def set(self, key: str, value: bytes, ttl: int = None):
        """Set raw bytes in both Cache tiers"""
        ttl_val = ttl or self.default_ttl
        
        # Write to DiskCache (L1)
        if self.disk_cache:
            try:
                self.disk_cache.set(key, value, expire=ttl_val)
            except Exception as e:
                logger.error(f"DiskCache set failed: {e}")

        # Write to Redis (L2)
        if self.redis:
            try:
                self.redis.setex(key, ttl_val, value)
            except Exception as e:
                logger.warning(f"Redis set failed: {e}")

    def delete(self, key: str):
        """Delete a key from both cache tiers"""
        try:
            if self.redis:
                self.redis.delete(key)
            if self.disk_cache:
                self.disk_cache.delete(key)
        except Exception as e:
            logger.error(f"Cache delete failed: {e}")

    def clear_expired(self):
        """Clean up expired items (mostly handles DiskCache maintenance)"""
        try:
            if self.disk_cache:
                count = self.disk_cache.expire()
                logger.info(f"🧹 Cleared {count} expired items from DiskCache")
        except Exception as e:
            logger.error(f"Cache cleanup failed: {e}")

    def generate_key(self, prefix: str, **kwargs) -> str:
        """Generate a stable cache key from arguments"""
        safe_kwargs = {k: str(v) for k, v in kwargs.items()}
        sorted_kwargs = dict(sorted(safe_kwargs.items()))
        key_str = json.dumps(sorted_kwargs, sort_keys=True)
        hash_str = hashlib.md5(key_str.encode()).hexdigest()
        return f"{prefix}:{hash_str}"

@lru_cache()
def get_cache_service() -> CacheService:
    return CacheService()
