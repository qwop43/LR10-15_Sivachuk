from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging
import os
from dotenv import load_dotenv

# Enable detailed logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

load_dotenv()

from database.utils import init_db
from cat_facts.router import router as cat_facts_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        # Don't raise, just continue without database
    yield

app = FastAPI(
    title="Cat Facts API",
    description="API для управління фактами про котів з PostgreSQL",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(cat_facts_router)

@app.get("/")
async def root():
    return {
        "message": "Cat Facts API with PostgreSQL",
        "status": "running",
        "database": "PostgreSQL on Render"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/test/db")
async def test_db_connection():
    from database.utils import test_connection
    connected = await test_connection()
    return {
        "database_connected": connected,
        "message": "Database test completed"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="debug")