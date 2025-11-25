import json
from typing import Any, Optional
from core.redis_client import redis_client
import logging

logger = logging.getLogger(__name__)

class CacheService:
    def __init__(self):
        self.redis = redis_client
        self.redis_available = False

    async def _ensure_redis(self):
        """Ensure Redis client is initialized"""
        if self.redis is None:
            try:
                from core.redis_client import get_redis
                self.redis = await get_redis()
                self.redis_available = True
                return True
            except Exception as e:
                logger.error(f"Redis initialization failed: {e}")
                self.redis_available = False
                return False
        return self.redis_available

    async def set_key(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set key-value pair in Redis with TTL"""
        try:
            if not await self._ensure_redis():
                logger.error("❌ Redis client not available")
                return False
                
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            await self.redis.set(key, value, ex=ttl)
            logger.info(f"✅ Cache set: {key} (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.error(f"❌ Cache set failed for {key}: {e}")
            return False

    async def get_key(self, key: str) -> Optional[Any]:
        """Get value from Redis by key"""
        try:
            if not await self._ensure_redis():
                logger.error("❌ Redis client not available")
                return None
                
            value = await self.redis.get(key)
            if value is not None:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        except Exception as e:
            logger.error(f"❌ Cache get failed for {key}: {e}")
            return None

    async def delete_key(self, key: str) -> bool:
        """Delete key from Redis"""
        try:
            if not await self._ensure_redis():
                logger.error("❌ Redis client not available")
                return False
                
            result = await self.redis.delete(key)
            deleted = result > 0
            if deleted:
                logger.info(f"✅ Cache deleted: {key}")
            else:
                logger.info(f"ℹ️  Cache key not found: {key}")
            return deleted
        except Exception as e:
            logger.error(f"❌ Cache delete failed for {key}: {e}")
            return False

    async def exists(self, key: str) -> bool:
        """Check if key exists in Redis"""
        try:
            if not await self._ensure_redis():
                logger.error("❌ Redis client not available")
                return False
                
            return await self.redis.exists(key) > 0
        except Exception as e:
            logger.error(f"❌ Cache exists check failed for {key}: {e}")
            return False

    async def get_keys(self, pattern: str = "*") -> list:
        """Get keys by pattern"""
        try:
            if not await self._ensure_redis():
                logger.error("❌ Redis client not available")
                return []
                
            return await self.redis.keys(pattern)
        except Exception as e:
            logger.error(f"❌ Cache keys failed for pattern {pattern}: {e}")
            return []

# Global cache service instance
cache_service = CacheService()