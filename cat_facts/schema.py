from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from database.base_schema import TimestampSchema

class CatFactBase(BaseModel):
    fact: str = Field(..., min_length=1, max_length=1000)
    source: str = Field(default="external")
    length: int = Field(default=0, ge=0)
    is_verified: bool = Field(default=True)  # Виправлено is_worldId на is_verified
    likes: int = Field(default=0, ge=0)

    model_config = {"from_attributes": True}

class CatFactCreate(CatFactBase):
    pass

class CatFactUpdate(BaseModel):
    fact: Optional[str] = Field(None, min_length=1, max_length=1000)
    source: Optional[str] = None
    is_verified: Optional[bool] = None  # Виправлено тут теж
    likes: Optional[int] = Field(None, ge=0)

class CatFactResponse(CatFactBase, TimestampSchema):
    id: int