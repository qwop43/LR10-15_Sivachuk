from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from .repository import CatFactRepository
from .schema import CatFactCreate, CatFactUpdate, CatFactResponse
from .models import CatFact
import httpx
import logging

logger = logging.getLogger(__name__)

class CatFactService:
    def __init__(self, repository: CatFactRepository):
        self.repository = repository
        logger.info("CatFactService initialized")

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
            
            return CatFactResponse.model_validate(fact)
        except Exception as e:
            logger.error(f"Error creating fact: {str(e)}")
            raise Exception(f"Error creating fact: {str(e)}")

    async def get_all_facts(self, skip: int = 0, limit: int = 100) -> List[CatFactResponse]:
        try:
            logger.info(f"Getting all facts, skip: {skip}, limit: {limit}")
            facts = await self.repository.get_multi(skip=skip, limit=limit)
            logger.info(f"Retrieved {len(facts)} facts")
            return [CatFactResponse.model_validate(fact) for fact in facts]
        except Exception as e:
            logger.error(f"Error getting facts: {str(e)}")
            raise Exception(f"Error getting facts: {str(e)}")

    async def get_fact_by_id(self, fact_id: int) -> Optional[CatFactResponse]:
        try:
            logger.info(f"Getting fact by ID: {fact_id}")
            fact = await self.repository.get(fact_id)
            if fact:
                logger.info(f"Found fact: {fact.id}")
                return CatFactResponse.model_validate(fact)
            logger.warning(f"Fact not found: {fact_id}")
            return None
        except Exception as e:
            logger.error(f"Error getting fact by id: {str(e)}")
            raise Exception(f"Error getting fact by id: {str(e)}")

    async def update_fact(self, fact_id: int, fact_data: CatFactUpdate) -> Optional[CatFactResponse]:
        try:
            logger.info(f"Updating fact ID: {fact_id}")
            update_data = fact_data.model_dump(exclude_unset=True)
            fact = await self.repository.update(fact_id, update_data)
            if fact:
                logger.info(f"Fact updated: {fact.id}")
                return CatFactResponse.model_validate(fact)
            return None
        except Exception as e:
            logger.error(f"Error updating fact: {str(e)}")
            raise Exception(f"Error updating fact: {str(e)}")

    async def delete_fact(self, fact_id: int) -> bool:
        try:
            logger.info(f"Deleting fact ID: {fact_id}")
            success = await self.repository.delete(fact_id)
            logger.info(f"Delete result: {success}")
            return success
        except Exception as e:
            logger.error(f"Error deleting fact: {str(e)}")
            raise Exception(f"Error deleting fact: {str(e)}")

    async def get_random_fact(self) -> Dict[str, Any]:
        try:
            logger.info("Getting random fact from external API")
            # Try to get from external API
            async with httpx.AsyncClient() as client:
                response = await client.get("https://catfact.ninja/fact")
                response.raise_for_status()
                data = response.json()
                logger.info("Successfully fetched from external API")
                return {"source": "api", "data": data}
        except Exception as e:
            logger.error(f"External API error: {str(e)}")
            # Fallback to database
            try:
                db_fact = await self.repository.get_random_fact()
                if db_fact:
                    logger.info("Fallback to database fact")
                    return {"source": "database", "data": CatFactResponse.model_validate(db_fact).model_dump()}
                return {"source": "error", "data": {"error": "No facts available"}}
            except Exception as db_error:
                logger.error(f"Database fallback error: {str(db_error)}")
                return {"source": "error", "data": {"error": f"API: {str(e)}, DB: {str(db_error)}"}}

    async def get_facts_stats(self) -> Dict[str, Any]:
        try:
            logger.info("Getting facts statistics")
            stats = await self.repository.get_stats()
            logger.info(f"Stats retrieved: {stats}")
            return stats
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            raise Exception(f"Error getting stats: {str(e)}")

    async def like_fact(self, fact_id: int) -> Optional[CatFactResponse]:
        try:
            logger.info(f"Liking fact ID: {fact_id}")
            fact = await self.repository.increment_likes(fact_id)
            if fact:
                logger.info(f"Fact liked: {fact.id}, likes: {fact.likes}")
                return CatFactResponse.model_validate(fact)
            return None
        except Exception as e:
            logger.error(f"Error liking fact: {str(e)}")
            raise Exception(f"Error liking fact: {str(e)}")

    async def search_facts(self, query: str, skip: int = 0, limit: int = 100) -> List[CatFactResponse]:
        try:
            logger.info(f"Searching facts with query: '{query}'")
            facts = await self.repository.search_facts(query, skip, limit)
            logger.info(f"Found {len(facts)} facts for query '{query}'")
            return [CatFactResponse.model_validate(fact) for fact in facts]
        except Exception as e:
            logger.error(f"Error searching facts: {str(e)}")
            raise Exception(f"Error searching facts: {str(e)}")