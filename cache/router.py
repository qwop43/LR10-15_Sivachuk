from fastapi import APIRouter, HTTPException, Query
from typing import Any
from .service import cache_service
from .models import CacheGetResponse, CacheDeleteResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/cache", tags=["cache"])

@router.post("/set")
async def set_cache(
    key: str = Query(..., description="Cache key"),
    value: str = Query(..., description="Cache value"),
    ttl: int = Query(3600, description="Time to live in seconds")
):
    """Set value in cache"""
    try:
        success = await cache_service.set_key(key, value, ttl)
        if success:
            return {"message": "Value cached successfully", "key": key, "ttl": ttl}
        else:
            raise HTTPException(status_code=500, detail="Failed to set cache value")
    except Exception as e:
        logger.error(f"Cache set error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/get/{key}", response_model=CacheGetResponse)
async def get_cache(key: str):
    """Get value from cache"""
    try:
        value = await cache_service.get_key(key)
        exists = value is not None
        return CacheGetResponse(key=key, value=value, exists=exists)
    except Exception as e:
        logger.error(f"Cache get error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/delete/{key}", response_model=CacheDeleteResponse)
async def delete_cache(key: str):
    """Delete key from cache"""
    try:
        deleted = await cache_service.delete_key(key)
        return CacheDeleteResponse(key=key, deleted=deleted)
    except Exception as e:
        logger.error(f"Cache delete error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/keys")
async def get_cache_keys(pattern: str = Query("*", description="Key pattern")):
    """Get cache keys by pattern"""
    try:
        keys = await cache_service.get_keys(pattern)
        return {"pattern": pattern, "keys": keys}
    except Exception as e:
        logger.error(f"Cache keys error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def cache_health():
    """Check Redis health"""
    try:
        # Test Redis connection
        await cache_service.redis.ping()
        return {"status": "healthy", "redis": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "redis": "disconnected", "error": str(e)}