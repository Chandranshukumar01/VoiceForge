"""
Redis Cache Backend for Multi-Tier Cache
Implements L3 distributed caching with Redis/Valkey
"""

import asyncio
import pickle
import logging
from typing import Optional, Dict, Any, Union
from dataclasses import dataclass
from datetime import datetime, timedelta
import redis.asyncio as redis
from redis.asyncio.connection import ConnectionPool

logger = logging.getLogger(__name__)


@dataclass
class RedisCacheConfig:
    """Configuration for Redis cache backend"""
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None
    ssl: bool = False
    socket_timeout: float = 5.0
    socket_connect_timeout: float = 5.0
    max_connections: int = 50
    default_ttl: int = 3600  # 1 hour default
    key_prefix: str = "voiceforge:cache:"


class RedisCacheBackend:
    """
    Redis/Valkey cache backend for L3 distributed caching
    Supports connection pooling, pipelining, and cluster mode
    """
    
    def __init__(self, config: Optional[RedisCacheConfig] = None):
        self.config = config or RedisCacheConfig()
        self._pool: Optional[ConnectionPool] = None
        self._client: Optional[redis.Redis] = None
        self._connected = False
        
    async def connect(self) -> bool:
        """Initialize Redis connection pool"""
        try:
            self._pool = ConnectionPool(
                host=self.config.host,
                port=self.config.port,
                db=self.config.db,
                password=self.config.password,
                ssl=self.config.ssl,
                socket_timeout=self.config.socket_timeout,
                socket_connect_timeout=self.config.socket_connect_timeout,
                max_connections=self.config.max_connections,
                decode_responses=False  # We handle binary data
            )
            
            self._client = redis.Redis(connection_pool=self._pool)
            
            # Test connection
            await self._client.ping()
            self._connected = True
            
            logger.info(f"✅ Redis cache connected ({self.config.host}:{self.config.port})")
            return True
            
        except Exception as e:
            logger.error(f"❌ Redis connection failed: {e}")
            self._connected = False
            return False
    
    async def disconnect(self):
        """Close Redis connection pool"""
        if self._pool:
            await self._pool.disconnect()
            self._connected = False
            logger.info("Redis cache disconnected")
    
    def _make_key(self, key: str) -> str:
        """Prefix key with namespace"""
        return f"{self.config.key_prefix}{key}"
    
    async def get(self, key: str) -> Optional[bytes]:
        """Get value from cache"""
        if not self._connected or not self._client:
            return None
        
        try:
            full_key = self._make_key(key)
            value = await self._client.get(full_key)
            
            if value:
                logger.debug(f"Redis cache hit: {key}")
                return value
            
            logger.debug(f"Redis cache miss: {key}")
            return None
            
        except Exception as e:
            logger.error(f"Redis get error for {key}: {e}")
            return None
    
    async def set(
        self, 
        key: str, 
        value: bytes, 
        ttl: Optional[int] = None,
        nx: bool = False  # Only set if not exists
    ) -> bool:
        """Set value in cache with optional TTL"""
        if not self._connected or not self._client:
            return False
        
        try:
            full_key = self._make_key(key)
            ttl = ttl or self.config.default_ttl
            
            if nx:
                # Only set if key doesn't exist
                result = await self._client.setnx(full_key, value)
                if result:
                    await self._client.expire(full_key, ttl)
            else:
                await self._client.setex(full_key, ttl, value)
            
            logger.debug(f"Redis cache set: {key} (TTL: {ttl}s)")
            return True
            
        except Exception as e:
            logger.error(f"Redis set error for {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if not self._connected or not self._client:
            return False
        
        try:
            full_key = self._make_key(key)
            result = await self._client.delete(full_key)
            return result > 0
            
        except Exception as e:
            logger.error(f"Redis delete error for {key}: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        if not self._connected or not self._client:
            return False
        
        try:
            full_key = self._make_key(key)
            result = await self._client.exists(full_key)
            return result > 0
            
        except Exception as e:
            logger.error(f"Redis exists error for {key}: {e}")
            return False
    
    async def ttl(self, key: str) -> int:
        """Get remaining TTL for key"""
        if not self._connected or not self._client:
            return -2  # Key doesn't exist
        
        try:
            full_key = self._make_key(key)
            return await self._client.ttl(full_key)
            
        except Exception as e:
            logger.error(f"Redis TTL error for {key}: {e}")
            return -2
    
    async def mget(self, keys: list) -> Dict[str, Optional[bytes]]:
        """Get multiple keys at once (pipelined)"""
        if not self._connected or not self._client:
            return {k: None for k in keys}
        
        try:
            full_keys = [self._make_key(k) for k in keys]
            values = await self._client.mget(full_keys)
            
            return {k: v for k, v in zip(keys, values)}
            
        except Exception as e:
            logger.error(f"Redis mget error: {e}")
            return {k: None for k in keys}
    
    async def mset(self, mapping: Dict[str, bytes], ttl: Optional[int] = None) -> bool:
        """Set multiple keys at once (pipelined)"""
        if not self._connected or not self._client:
            return False
        
        try:
            pipe = self._client.pipeline()
            ttl = ttl or self.config.default_ttl
            
            for key, value in mapping.items():
                full_key = self._make_key(key)
                pipe.setex(full_key, ttl, value)
            
            await pipe.execute()
            logger.debug(f"Redis cache mset: {len(mapping)} keys")
            return True
            
        except Exception as e:
            logger.error(f"Redis mset error: {e}")
            return False
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get Redis server statistics"""
        if not self._connected or not self._client:
            return {"error": "Not connected"}
        
        try:
            info = await self._client.info()
            return {
                "connected": True,
                "used_memory": info.get("used_memory", 0),
                "used_memory_human": info.get("used_memory_human", "0B"),
                "connected_clients": info.get("connected_clients", 0),
                "total_keys": await self._client.dbsize(),
                "hits": info.get("keyspace_hits", 0),
                "misses": info.get("keyspace_misses", 0),
                "hit_rate": info.get("keyspace_hits", 0) / (info.get("keyspace_hits", 0) + info.get("keyspace_misses", 1)),
            }
            
        except Exception as e:
            logger.error(f"Redis stats error: {e}")
            return {"error": str(e)}
    
    async def clear_all(self) -> bool:
        """Clear all cache keys (use with caution!)"""
        if not self._connected or not self._client:
            return False
        
        try:
            # Only clear keys with our prefix
            pattern = self._make_key("*")
            keys = []
            async for key in self._client.scan_iter(match=pattern):
                keys.append(key)
            
            if keys:
                await self._client.delete(*keys)
                logger.warning(f"Cleared {len(keys)} cache keys")
            
            return True
            
        except Exception as e:
            logger.error(f"Redis clear error: {e}")
            return False


class ModelCacheManager:
    """
    High-level manager for model caching with Redis
    Handles serialization and cache policies
    """
    
    def __init__(self, redis_backend: RedisCacheBackend):
        self.redis = redis_backend
        
    async def cache_model_state(
        self, 
        model_id: str, 
        state_dict: Dict, 
        ttl: Optional[int] = None
    ) -> bool:
        """Cache PyTorch model state dict"""
        try:
            serialized = pickle.dumps(state_dict, protocol=pickle.HIGHEST_PROTOCOL)
            return await self.redis.set(f"model:{model_id}", serialized, ttl=ttl)
        except Exception as e:
            logger.error(f"Model cache error for {model_id}: {e}")
            return False
    
    async def get_model_state(self, model_id: str) -> Optional[Dict]:
        """Retrieve cached model state dict"""
        try:
            data = await self.redis.get(f"model:{model_id}")
            if data:
                return pickle.loads(data)
            return None
        except Exception as e:
            logger.error(f"Model retrieve error for {model_id}: {e}")
            return None
    
    async def cache_transcript(
        self, 
        transcript_id: str, 
        transcript_data: Dict, 
        ttl: int = 86400  # 24 hours
    ) -> bool:
        """Cache transcript result"""
        try:
            serialized = pickle.dumps(transcript_data)
            return await self.redis.set(f"transcript:{transcript_id}", serialized, ttl=ttl)
        except Exception as e:
            logger.error(f"Transcript cache error: {e}")
            return False
    
    async def get_transcript(self, transcript_id: str) -> Optional[Dict]:
        """Retrieve cached transcript"""
        try:
            data = await self.redis.get(f"transcript:{transcript_id}")
            if data:
                return pickle.loads(data)
            return None
        except Exception as e:
            logger.error(f"Transcript retrieve error: {e}")
            return None


# Singleton instances
_redis_backend: Optional[RedisCacheBackend] = None
_model_cache: Optional[ModelCacheManager] = None


def get_redis_backend(config: Optional[RedisCacheConfig] = None) -> RedisCacheBackend:
    """Get singleton Redis backend"""
    global _redis_backend
    if _redis_backend is None:
        _redis_backend = RedisCacheBackend(config)
    return _redis_backend


def get_model_cache_manager(redis_backend: Optional[RedisCacheBackend] = None) -> ModelCacheManager:
    """Get singleton model cache manager"""
    global _model_cache
    if _model_cache is None:
        if redis_backend is None:
            redis_backend = get_redis_backend()
        _model_cache = ModelCacheManager(redis_backend)
    return _model_cache
