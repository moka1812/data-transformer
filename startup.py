#!/usr/bin/env python3
"""
Startup script to ensure Redis is ready before starting the FastAPI app
"""
import asyncio
import os
import sys
from redis.asyncio import Redis
from redis.exceptions import ConnectionError


async def wait_for_redis():
    """Wait for Redis to be ready"""
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    max_retries = 30
    retry_delay = 2

    print(f"🔍 Waiting for Redis at {redis_url}...")

    for attempt in range(max_retries):
        try:
            redis = Redis.from_url(redis_url, decode_responses=True)
            await redis.ping()
            await redis.close()
            print("✅ Redis is ready!")
            return True
        except ConnectionError as e:
            print(f"⏳ Redis not ready (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay)
            else:
                print("❌ Redis connection failed after maximum retries")
                return False
        except Exception as e:
            print(f"❌ Unexpected error connecting to Redis: {e}")
            return False

    return False


if __name__ == "__main__":
    print("🚀 Starting Data Transformer API...")
    # Wait for Redis synchronously
    if not asyncio.run(wait_for_redis()):
        print("❌ Failed to connect to Redis. Exiting.")
        sys.exit(1)

    try:
        import uvicorn
        from app.main import app

        print("✅ Starting FastAPI application...")
        uvicorn.run(
            "app.main:app", host="0.0.0.0", port=8000, reload=False, log_level="info"
        )
    except Exception as e:
        print(f"❌ Failed to start FastAPI application: {e}")
        sys.exit(1)
