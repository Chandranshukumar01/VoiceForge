"""
Redis cache service implementation.
"""

import logging
from typing import Optional, Any, Union
import json

from .client import RedisClient
from .serializer import CacheSerializer

logger = logging.getLogger(__name__)


class RedisCacheService:
    """
    L3 distributed caching with Redis/Valkey
    """
    
    def __init__(self, host: str = "localhost", port: int = 6379):
        self.client = RedisClient(host, port)
        self.serializer = CacheSerializer()
        self._connected = False
    
    async def connect(self):
        """Connect to Redis"""
        await self.client.connect()
        self._connected = True
        logger.info(f"Connected to Redis at {self.client.host}:{self.client.port}")
    
    async def disconnect(self):
        """Disconnect from Redis"""
        await self.client.disconnect()
        self._connected = False
    
    async def get(self, key: str) -> Optional[Any]:
        """Get cached value"""
        if not self._connected:
            return None
        
        data = await self.client.get(key)
        if data:
            try:
                return self.serializer.deserialize(data, use_json=True)
            except json.JSONDecodeError:
                return data
        return None
    
    async def set(self, key: str, value: Any, expire: int = 3600):
        """Cache value with expiration"""
        if not self._connected:
            return
        
        serialized = self.serializer.serialize(value, use_json=True)
        await self.client.set(key, serialized, expire=expire)
    
    async def delete(self, key: str):
        """Delete cached value"""
        if self._connected:
            await self.client.delete(key)
    
    async def health_check(self) -> bool:
        """Check Redis connection health"""
        return self._connected


# Singleton
_service: Optional[RedisCacheService] = None


def get_redis_cache_service() -> RedisCacheService:
    """Get singleton Redis cache service"""
    global _service
    if _service is None:
        _service = RedisCacheService()
    return _service
