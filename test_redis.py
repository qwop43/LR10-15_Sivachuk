import asyncio
import os
from dotenv import load_dotenv
from redis.asyncio import Redis

load_dotenv()

async def test_redis_connection():
    redis_url = os.getenv("REDIS_URL")
    print(f"Redis URL: {redis_url.split('@')[0]}@***")
    
    try:
        redis_client = Redis.from_url(
            redis_url,
            encoding="utf-8",
            decode_responses=True,
            ssl_cert_reqs=None
        )
        
        # Test connection
        await redis_client.ping()
        print("✅ Redis connection successful!")
        
        # Test set/get
        await redis_client.set("test_key", "test_value", ex=60)
        value = await redis_client.get("test_key")
        print(f"✅ Test value retrieved: {value}")
        
        await redis_client.close()
        
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_redis_connection())