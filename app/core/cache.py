import os
import redis

redis_client = None

REDIS_URL = os.getenv("REDIS_URL")

if REDIS_URL:
    try:
        redis_client = redis.Redis.from_url(
            REDIS_URL,
            decode_responses=True
        )
        redis_client.ping()  # test connection
    except Exception:
        redis_client = None
        

