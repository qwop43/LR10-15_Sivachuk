from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging
import os
from dotenv import load_dotenv

# Enable detailed logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

from database.utils import init_db
from cat_facts.router import router as cat_facts_router
from cache.router import router as cache_router
from core.redis_client import init_redis, close_redis

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting application...")
    
    # Initialize database
    try:
        await init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")

    # Initialize Redis
    try:
        await init_redis()
        logger.info("✅ Redis initialized successfully")
    except Exception as e:
        logger.error(f"❌ Redis initialization failed: {e}")

    logger.info("✅ Application startup complete")
    yield

    # Cleanup
    await close_redis()
    logger.info("🔴 Application shutdown")

app = FastAPI(
    title="Cat Facts API",
    description="API для управління фактами про котів з PostgreSQL та Redis",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(cat_facts_router)
app.include_router(cache_router)

@app.get("/")
async def root():
    return {
        "message": "Cat Facts API with PostgreSQL & Redis",
        "status": "running", 
        "database": "PostgreSQL on Render",
        "cache": "Redis on Upstash"
    }

@app.get("/health")
async def health_check():
    from core.redis_client import redis_client
    from database.utils import test_connection
    
    db_connected = await test_connection()
    redis_connected = redis_client is not None
    
    return {
        "status": "healthy",
        "database": "connected" if db_connected else "disconnected",
        "redis": "connected" if redis_connected else "disconnected"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="info")