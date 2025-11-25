from redis.asyncio import Redis as AsyncRedis
from .config import settings
import logging

logger = logging.getLogger(__name__)

# Global redis instance
redis_client: AsyncRedis = None

async def get_redis() -> AsyncRedis:
    """Create and return Redis client"""
    global redis_client
    try:
        if redis_client is None:
            redis_client = AsyncRedis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                ssl_cert_reqs=None
            )
            # Test connection
            await redis_client.ping()
            logger.info("✅ Redis connected successfully")
        return redis_client
    except Exception as e:
        logger.error(f"❌ Redis connection failed: {e}")
        raise

async def init_redis():
    """Initialize Redis connection"""
    global redis_client
    try:
        redis_client = await get_redis()
        logger.info("✅ Redis initialized successfully")
    except Exception as e:
        logger.error(f"❌ Redis initialization failed: {e}")
        redis_client = None

async def close_redis():
    """Close Redis connection"""
    global redis_client
    if redis_client:
        await redis_client.aclose()  # Використовуємо aclose() замість close()
        redis_client = None
        logger.info("✅ Redis connection closed")