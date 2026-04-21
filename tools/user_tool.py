# 验证环境快照：
# Python 3.12.x

from services.cache_service import (
    get_cache,
    set_cache,
    get_user_info_cache_key,
    USER_INFO_CACHE_TTL,
)


def get_user_info_raw(user_id: str) -> str:
    fake_user_data = {
        "1001": "用户1001：张三，VIP会员",
        "1002": "用户1002：李四，普通会员",
        "1003": "用户1003：王五，新注册用户"
    }
    return fake_user_data.get(user_id, f"未查询到用户 {user_id} 的信息")



def get_user_info(user_id: str) -> str:
    key = get_user_info_cache_key(user_id)

    cached_result = get_cache(key)
    if cached_result:
        return cached_result

    result = get_user_info_raw(user_id)
    set_cache(key, result, USER_INFO_CACHE_TTL)

    return result