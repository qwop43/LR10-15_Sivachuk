import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    REDIS_URL: str
    CAT_API_URL: str = "https://catfact.ninja"
    
    # Cache TTLs
    CAT_FACT_CACHE_TTL: int = 300  # 5 minutes
    STATS_CACHE_TTL: int = 600     # 10 minutes
    
    class Config:
        env_file = ".env"

settings = Settings()