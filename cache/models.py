from pydantic import BaseModel
from typing import Any, Optional

class CacheSetRequest(BaseModel):
    key: str
    value: str
    ttl: int = 3600

class CacheGetResponse(BaseModel):
    key: str
    value: Optional[Any]
    exists: bool

class CacheDeleteResponse(BaseModel):
    key: str
    deleted: bool