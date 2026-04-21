# 验证环境快照：
# Python 3.12.x
# redis 最新版

import logging
import os

import redis

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))

r = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True
)


def get_weather(city: str) -> str:
    fake_weather_data = {
        "北京": "晴，28℃",
        "上海": "小雨，24℃",
        "广州": "多云，31℃"
    }
    return fake_weather_data.get(city, f"{city} 的天气信息暂未收录")


def get_weather_cache_key(city: str) -> str:
    return f"cache:weather:{city}"


def get_weather_with_cache(city: str, ttl: int = 60) -> str:
    key = get_weather_cache_key(city)

    cached_result = r.get(key)
    if cached_result:
        logger.info(f"缓存命中, key={key}")
        return cached_result

    logger.info(f"缓存未命中, key={key}，开始执行原始工具")
    result = get_weather(city)

    r.setex(key, ttl, result)
    logger.info(f"已写入缓存, key={key}, ttl={ttl}")

    return result


if __name__ == "__main__":
    city = "北京"

    # 先删除旧缓存，方便重复观察
    r.delete(get_weather_cache_key(city))

    print("第一次查询：")
    result1 = get_weather_with_cache(city, ttl=60)
    print(result1)

    print("\n第二次查询：")
    result2 = get_weather_with_cache(city, ttl=60)
    print(result2)