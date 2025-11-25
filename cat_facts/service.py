from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from .repository import CatFactRepository
from .schema import CatFactCreate, CatFactUpdate, CatFactResponse
from .models import CatFact
from core.config import settings
from cache.service import cache_service
import httpx
import logging

logger = logging.getLogger(__name__)

class CatFactService:
    def __init__(self, repository: CatFactRepository):
        self.repository = repository

    async def create_fact(self, fact_data: CatFactCreate) -> CatFactResponse:
        try:
            logger.info(f"Creating fact: {fact_data.fact[:50]}...")
            
            # Auto-calculate length if not provided
            fact_data_dict = fact_data.model_dump()
            if not fact_data_dict.get('length'):
                fact_data_dict['length'] = len(fact_data.fact)
                logger.info(f"Auto-calculated length: {fact_data_dict['length']}")
            
            fact = await self.repository.create(CatFactCreate(**fact_data_dict))
            logger.info(f"Fact created with ID: {fact.id}")
            
            # Invalidate cache
            await self._invalidate_caches()
            
            return CatFactResponse.model_validate(fact)
        except Exception as e:
            logger.error(f"Error creating fact: {str(e)}")
            raise Exception(f"Error creating fact: {str(e)}")

    async def get_all_facts(self, skip: int = 0, limit: int = 100) -> List[CatFactResponse]:
        cache_key = f"cat_facts:all:{skip}:{limit}"
        
        # Try cache first
        cached = await cache_service.get_key(cache_key)
        if cached:
            logger.info(f"✅ Cache hit for {cache_key}")
            return [CatFactResponse.model_validate(item) for item in cached]
        
        logger.info(f"❌ Cache miss for {cache_key}")
        facts = await self.repository.get_multi(skip=skip, limit=limit)
        result = [CatFactResponse.model_validate(fact) for fact in facts]
        
        # Cache the result
        await cache_service.set_key(
            cache_key, 
            [item.model_dump() for item in result],
            ttl=settings.CAT_FACT_CACHE_TTL
        )
        
        return result

    async def get_fact_by_id(self, fact_id: int) -> Optional[CatFactResponse]:
        cache_key = f"cat_fact:{fact_id}"
        
        # Try cache first
        cached = await cache_service.get_key(cache_key)
        if cached:
            logger.info(f"✅ Cache hit for {cache_key}")
            return CatFactResponse.model_validate(cached)
        
        logger.info(f"❌ Cache miss for {cache_key}")
        fact = await self.repository.get(fact_id)
        if not fact:
            return None
            
        result = CatFactResponse.model_validate(fact)
        await cache_service.set_key(cache_key, result.model_dump(), ttl=settings.CAT_FACT_CACHE_TTL)
        
        return result

    async def update_fact(self, fact_id: int, fact_data: CatFactUpdate) -> Optional[CatFactResponse]:
        try:
            update_data = fact_data.model_dump(exclude_unset=True)
            fact = await self.repository.update(fact_id, update_data)
            if not fact:
                return None
                
            # Update cache
            cache_key = f"cat_fact:{fact_id}"
            result = CatFactResponse.model_validate(fact)
            await cache_service.set_key(cache_key, result.model_dump(), ttl=settings.CAT_FACT_CACHE_TTL)
            
            # Invalidate list caches
            await self._invalidate_list_caches()
            
            return result
        except Exception as e:
            logger.error(f"Error updating fact: {str(e)}")
            raise Exception(f"Error updating fact: {str(e)}")

    async def delete_fact(self, fact_id: int) -> bool:
        success = await self.repository.delete(fact_id)
        if success:
            # Clear cache
            await cache_service.delete_key(f"cat_fact:{fact_id}")
            await self._invalidate_list_caches()
        
        return success

    async def get_random_fact(self) -> Dict[str, Any]:
        cache_key = "cat_fact:random:external"
        
        # Try cache first
        cached = await cache_service.get_key(cache_key)
        if cached:
            logger.info("✅ Cache hit for external cat fact")
            return {"source": "cache", "data": cached}
        
        logger.info("❌ Cache miss for external cat fact")
        # Fetch from external API
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{settings.CAT_API_URL}/fact")
                response.raise_for_status()
                data = response.json()
                
                # Cache the result
                await cache_service.set_key(cache_key, data, ttl=settings.CAT_FACT_CACHE_TTL)
                
                return {"source": "api", "data": data}
            except httpx.RequestError as e:
                # Fallback to database
                db_fact = await self.repository.get_random_fact()
                if db_fact:
                    return {"source": "database", "data": CatFactResponse.model_validate(db_fact).model_dump()}
                raise Exception(f"External API error and no local facts: {str(e)}")

    async def get_facts_stats(self) -> Dict[str, Any]:
        cache_key = "cat_facts:stats"
        
        # Try cache first
        cached = await cache_service.get_key(cache_key)
        if cached:
            logger.info("✅ Cache hit for stats")
            return cached
        
        logger.info("❌ Cache miss for stats")
        stats = await self.repository.get_stats()
        
        # Cache the result
        await cache_service.set_key(cache_key, stats, ttl=settings.STATS_CACHE_TTL)
        
        return stats

    async def like_fact(self, fact_id: int) -> Optional[CatFactResponse]:
        fact = await self.repository.increment_likes(fact_id)
        if fact:
            # Update cache
            cache_key = f"cat_fact:{fact_id}"
            result = CatFactResponse.model_validate(fact)
            await cache_service.set_key(cache_key, result.model_dump(), ttl=settings.CAT_FACT_CACHE_TTL)
            
            # Invalidate stats cache
            await cache_service.delete_key("cat_facts:stats")
            
            return result
        return None

    async def search_facts(self, query: str, skip: int = 0, limit: int = 100) -> List[CatFactResponse]:
        facts = await self.repository.search_facts(query, skip, limit)
        return [CatFactResponse.model_validate(fact) for fact in facts]

    async def _invalidate_list_caches(self):
        """Invalidate all list caches"""
        try:
            keys = await cache_service.get_keys("cat_facts:all:*")
            for key in keys:
                await cache_service.delete_key(key)
            await cache_service.delete_key("cat_facts:stats")
            logger.info("✅ List caches invalidated")
        except Exception as e:
            logger.error(f"Error invalidating caches: {e}")

    async def _invalidate_caches(self):
        """Invalidate all relevant caches"""
        await self._invalidate_list_caches()