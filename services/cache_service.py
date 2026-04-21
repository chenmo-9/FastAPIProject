# 验证环境快照：
# Python 3.12.x
# redis 最新版

import logging


logger = logging.getLogger(__name__)

import redis

from config import (
    REDIS_HOST,
    REDIS_PORT,
    REDIS_DB,
    WEATHER_CACHE_TTL,
    USER_INFO_CACHE_TTL,
)
from core.constants import CACHE_WEATHER_PREFIX, CACHE_USER_INFO_PREFIX



r = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True
)




def get_cache(key: str) -> str | None:
    value = r.get(key)
    if value:
        logger.info(f"缓存命中, key={key}")
    else:
        logger.info(f"缓存未命中, key={key}")
    return value


def set_cache(key: str, value: str, ttl: int) -> None:
    r.setex(key, ttl, value)
    logger.info(f"已写入缓存, key={key}, ttl={ttl}")


def clear_cache(key: str) -> None:
    r.delete(key)
    logger.info(f"已删除缓存, key={key}")

def get_weather_cache_key(city: str) -> str:
    return f"{CACHE_WEATHER_PREFIX}:{city}"


def get_user_info_cache_key(user_id: str) -> str:
    return f"{CACHE_USER_INFO_PREFIX}:{user_id}"