import random

from config.redis_client import get_redis

OTP_TTL_SECONDS = 300  # 5 minutes, LLD §3.2


def _key(identifier: str) -> str:
    return f'otp:{identifier}'


def generate_and_store_otp(identifier: str) -> str:
    otp = f'{random.randint(0, 999999):06d}'
    get_redis().set(_key(identifier), otp, ex=OTP_TTL_SECONDS)
    return otp


def verify_and_consume_otp(identifier: str, otp: str) -> bool:
    r = get_redis()
    key = _key(identifier)
    stored = r.get(key)
    if stored is not None and stored == otp:
        r.delete(key)
        return True
    return False
