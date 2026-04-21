# 验证环境快照：
# Python 3.12.x
# redis 最新版

import json

import redis

# 1. 连接 Redis
r = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)


def get_session_key(session_id: str) -> str:
    return f"chat:session:{session_id}"


def get_history(session_id: str) -> list:
    key = get_session_key(session_id)
    data = r.get(key)

    if not data:
        return []

    return json.loads(data)


def save_history(session_id: str, history: list) -> None:
    key = get_session_key(session_id)
    r.set(key, json.dumps(history, ensure_ascii=False))


def append_message(session_id: str, role: str, content: str) -> None:
    history = get_history(session_id)
    history.append({
        "role": role,
        "content": content
    })
    save_history(session_id, history)


if __name__ == "__main__":
    session_id = "demo_001"

    # 清空旧数据，方便重复测试
    r.delete(get_session_key(session_id))

    append_message(session_id, "user", "MySQL是什么？")
    append_message(session_id, "assistant", "MySQL 是一个关系型数据库。")
    append_message(session_id, "user", "那 Redis 呢？")

    history = get_history(session_id)

    print("当前 history：")
    for i, msg in enumerate(history, 1):
        print(f"{i}. role={msg['role']}, content={msg['content']}")