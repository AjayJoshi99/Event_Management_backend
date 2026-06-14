import redis

from app.core.config import settings

redis_server = redis.Redis.from_url(
    settings.REDIS_URL,
    decode_responses=True
)