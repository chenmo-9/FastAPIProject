
# 验证环境快照：
# Python 3.12.x

from services.cache_service import (
    get_cache,
    set_cache,
    get_weather_cache_key,
    WEATHER_CACHE_TTL,
)


def get_weather_raw(city: str) -> str:
    fake_weather_data = {
        "北京": "晴，28℃",
        "上海": "小雨，24℃",
        "广州": "多云，31℃"
    }
    return fake_weather_data.get(city, f"{city} 的天气信息暂未收录")


def get_weather(city: str) -> str:
    key = get_weather_cache_key(city)

    cached_result = get_cache(key)
    if cached_result:
        return cached_result

    result = get_weather_raw(city)
    set_cache(key, result, WEATHER_CACHE_TTL)
    return result