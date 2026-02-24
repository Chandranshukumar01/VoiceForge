"""
Redis client wrapper.
"""

import redis.asyncio as redis
from typing import Optional, Any
import json


class RedisClient:
    """Redis client wrapper with connection pooling"""
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.host = host
        self.port = port
        self.db = db
        self._client: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis"""
        self._client = redis.Redis(
            host=self.host,
            port=self.port,
            db=self.db,
            decode_responses=True
        )
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self._client:
            await self._client.close()
    
    async def get(self, key: str) -> Optional[str]:
        """Get value by key"""
        if not self._client:
            return None
        return await self._client.get(key)
    
    async def set(self, key: str, value: str, expire: int = None):
        """Set value with optional expiration"""
        if self._client:
            await self._client.set(key, value, ex=expire)
    
    async def delete(self, key: str):
        """Delete key"""
        if self._client:
            await self._client.delete(key)
