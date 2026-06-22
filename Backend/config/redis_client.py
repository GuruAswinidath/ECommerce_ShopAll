import redis
from django.conf import settings

_client = None


def get_redis():
    """Lazy singleton Redis client (LLD §3.2 OTP cache)."""
    global _client
    if _client is None:
        _client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _client
