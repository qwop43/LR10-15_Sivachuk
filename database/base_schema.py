from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Generic, TypeVar

T = TypeVar('T')

class BaseSchema(BaseModel):
    model_config = {"from_attributes": True}

class TimestampSchema(BaseSchema):
    created_at: datetime
    updated_at: datetime

class SoftDeleteSchema(BaseSchema):
    is_deleted: bool = False

class ResponseSchema(BaseModel, Generic[T]):
    success: bool = True
    message: str = ""
    data: Optional[T] = None

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    size: int
    pages: int