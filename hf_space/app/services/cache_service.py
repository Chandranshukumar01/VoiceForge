import redis
import json
import hashlib
import logging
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
        
        # Try Redis first
        try:
            self.redis = redis.from_url(settings.redis_url, decode_responses=False)
            self.redis.ping()
            logger.info("✅ Redis Cache connected")
        except Exception as e:
            logger.warning(f"⚠️ Redis unavailable, falling back to DiskCache: {e}")
            self.redis = None
            
            # Fallback to DiskCache
            try:
                import diskcache
                cache_dir = "./cache_data"
                self.disk_cache = diskcache.Cache(cache_dir)
                logger.info(f"💾 DiskCache initialized at {cache_dir}")
            except Exception as e:
                logger.error(f"❌ DiskCache init failed: {e}")

    def get(self, key: str) -> Optional[bytes]:
        """Get raw bytes from cache"""
        try:
            if self.redis:
                return self.redis.get(key)
            elif self.disk_cache:
                return self.disk_cache.get(key)
        except Exception as e:
            logger.error(f"Cache get failed: {e}")
        return None

    def set(self, key: str, value: bytes, ttl: int = None):
        """Set raw bytes in cache"""
        try:
            ttl_val = ttl or self.default_ttl
            
            if self.redis:
                self.redis.setex(key, ttl_val, value)
            elif self.disk_cache:
                self.disk_cache.set(key, value, expire=ttl_val)
        except Exception as e:
             logger.error(f"Cache set failed: {e}")

    def generate_key(self, prefix: str, **kwargs) -> str:
        """Generate a stable cache key from arguments"""
        # Convert all values to string for stability
        safe_kwargs = {k: str(v) for k, v in kwargs.items()}
        sorted_kwargs = dict(sorted(safe_kwargs.items()))
        key_str = json.dumps(sorted_kwargs, sort_keys=True)
        hash_str = hashlib.md5(key_str.encode()).hexdigest()
        return f"{prefix}:{hash_str}"

@lru_cache()
def get_cache_service() -> CacheService:
    return CacheService()
