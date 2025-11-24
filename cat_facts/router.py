from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from database.utils import get_db
from .repository import CatFactRepository
from .service import CatFactService
from .schema import CatFactCreate, CatFactUpdate, CatFactResponse

router = APIRouter(prefix="/facts", tags=["cat_facts"])

def get_cat_fact_service(db: AsyncSession = Depends(get_db)) -> CatFactService:
    repository = CatFactRepository(db)
    return CatFactService(repository)

@router.post("/", response_model=CatFactResponse, status_code=status.HTTP_201_CREATED)
async def create_fact(
    fact_data: CatFactCreate,
    service: CatFactService = Depends(get_cat_fact_service)
):
    return await service.create_fact(fact_data)

@router.get("/", response_model=List[CatFactResponse])
async def get_all_facts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: CatFactService = Depends(get_cat_fact_service)
):
    return await service.get_all_facts(skip=skip, limit=limit)

@router.get("/{fact_id}", response_model=CatFactResponse)
async def get_fact(
    fact_id: int,
    service: CatFactService = Depends(get_cat_fact_service)
):
    fact = await service.get_fact_by_id(fact_id)
    if not fact:
        raise HTTPException(status_code=404, detail="Fact not found")
    return fact

@router.put("/{fact_id}", response_model=CatFactResponse)
async def update_fact(
    fact_id: int,
    fact_data: CatFactUpdate,
    service: CatFactService = Depends(get_cat_fact_service)
):
    fact = await service.update_fact(fact_id, fact_data)
    if not fact:
        raise HTTPException(status_code=404, detail="Fact not found")
    return fact

@router.delete("/{fact_id}")
async def delete_fact(
    fact_id: int,
    service: CatFactService = Depends(get_cat_fact_service)
):
    success = await service.delete_fact(fact_id)
    if not success:
        raise HTTPException(status_code=404, detail="Fact not found")
    return {"message": "Fact deleted successfully"}

@router.get("/external/random")
async def get_random_external_fact(
    service: CatFactService = Depends(get_cat_fact_service)
):
    try:
        return await service.get_random_fact()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats/summary")
async def get_facts_stats(
    service: CatFactService = Depends(get_cat_fact_service)
):
    return await service.get_facts_stats()

@router.post("/{fact_id}/like", response_model=CatFactResponse)
async def like_fact(
    fact_id: int,
    service: CatFactService = Depends(get_cat_fact_service)
):
    fact = await service.like_fact(fact_id)
    if not fact:
        raise HTTPException(status_code=404, detail="Fact not found")
    return fact

@router.get("/search/query")
async def search_facts(
    query: str = Query(..., min_length=1, max_length=100),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: CatFactService = Depends(get_cat_fact_service)
):
    return await service.search_facts(query, skip, limit)