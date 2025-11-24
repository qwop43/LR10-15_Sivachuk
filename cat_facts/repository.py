from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from database.base_repository import BaseRepository
from .models import CatFact
from .schema import CatFactCreate, CatFactUpdate

class CatFactRepository(BaseRepository[CatFact, CatFactCreate, CatFactUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(CatFact, db)

    async def get_random_fact(self) -> Optional[CatFact]:
        result = await self.db.execute(
            select(CatFact).order_by(func.random()).limit(1)
        )
        return result.scalar_one_or_none()

    async def get_by_source(self, source: str, skip: int = 0, limit: int = 100) -> List[CatFact]:
        result = await self.db.execute(
            select(CatFact)
            .where(CatFact.source == source)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def search_facts(self, query: str, skip: int = 0, limit: int = 100) -> List[CatFact]:
        result = await self.db.execute(
            select(CatFact)
            .where(CatFact.fact.ilike(f"%{query}%"))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_stats(self) -> Dict[str, Any]:
        # Total facts count
        total_result = await self.db.execute(select(func.count(CatFact.id)))
        total_facts = total_result.scalar()

        # Verified facts count
        verified_result = await self.db.execute(
            select(func.count(CatFact.id)).where(CatFact.is_verified == True)
        )
        verified_facts = verified_result.scalar()

        # Average fact length
        avg_length_result = await self.db.execute(select(func.avg(CatFact.length)))
        avg_length = avg_length_result.scalar() or 0

        # Total likes
        total_likes_result = await self.db.execute(select(func.sum(CatFact.likes)))
        total_likes = total_likes_result.scalar() or 0

        return {
            "total_facts": total_facts,
            "verified_facts": verified_facts,
            "unverified_facts": total_facts - verified_facts,
            "average_length": round(avg_length, 2),
            "total_likes": total_likes
        }

    async def increment_likes(self, fact_id: int) -> Optional[CatFact]:
        fact = await self.get(fact_id)
        if fact:
            fact.likes += 1
            await self.db.commit()
            await self.db.refresh(fact)
        return fact