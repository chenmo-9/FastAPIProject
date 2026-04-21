# 验证环境快照：
# Python 3.12.x
# redis 最新版

import json
import redis
import logging

from config import REDIS_HOST, REDIS_PORT, REDIS_DB
from core.constants import REDIS_CHAT_SESSION_PREFIX

logger = logging.getLogger(__name__)

r = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True
)

def get_session_key(session_id: str) -> str:
    return f"{REDIS_CHAT_SESSION_PREFIX}:{session_id}"


def get_history(session_id: str) -> list:
    key = get_session_key(session_id)
    data = r.get(key)

    if not data:
        logger.info(f"Redis 中未找到 session history, session_id={session_id}")
        return []

    history = json.loads(data)
    logger.info(f"从 Redis 读取 history, session_id={session_id}, history_length={len(history)}")
    return history


def save_history(session_id: str, history: list) -> None:
    key = get_session_key(session_id)
    r.set(key, json.dumps(history, ensure_ascii=False))
    logger.info(f"已写入 Redis history, session_id={session_id}, history_length={len(history)}")


def append_message(session_id: str, role: str, content: str) -> None:
    history = get_history(session_id)
    history.append({
        "role": role,
        "content": content
    })
    save_history(session_id, history)


def append_round(session_id: str, user_message: str, assistant_message: str) -> None:
    history = get_history(session_id)
    history.append({
        "role": "user",
        "content": user_message
    })
    history.append({
        "role": "assistant",
        "content": assistant_message
    })
    save_history(session_id, history)


def clear_history(session_id: str) -> None:
    key = get_session_key(session_id)
    r.delete(key)
    logger.info(f"已清空 Redis history, session_id={session_id}")