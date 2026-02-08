import os
from fastapi import HTTPException, Request
from redis import Redis
from redis.exceptions import RedisError

RATE_LIMIT = 10   # requests
WINDOW = 60       # seconds

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")

try:
    redis_client = Redis(
        host=REDIS_HOST,
        port=6379,
        decode_responses=True
    )
    redis_client.ping()
except RedisError:
    redis_client = None


def rate_limit(request: Request):
    # Fail open if Redis is unavailable
    if redis_client is None:
        return

    ip = request.client.host
    key = f"rate:{ip}"

    try:
        current = redis_client.get(key)

        if current and int(current) >= RATE_LIMIT:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later."
            )

        # Increment first
        count = redis_client.incr(key)

        # Set expiry ONLY on first request
        if count == 1:
            redis_client.expire(key, WINDOW)

    except RedisError:
        # Fail open on Redis error
        return
