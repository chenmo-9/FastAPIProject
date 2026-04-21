# 验证环境快照：
# Python 3.12.x
# pytest 最新版
# fastapi 0.115.x+

import sys
from pathlib import Path

from fastapi.testclient import TestClient

# 把项目根目录加入 Python 模块搜索路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from main import app

client = TestClient(app)


def test_chat_general():
    response = client.post(
        "/api/chat",
        json={
            "message": "你好啊",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "general"
    assert data["tool_result"] == ""
    assert data["answer"] != ""

    assert meta["retrieved_context"] == ""
    assert "history_length" in meta

def test_chat_tool_weather():
    response = client.post(
        "/api/chat",
        json={
            "message": "帮我查一下北京天气",
            "history": []
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["query_type"] == "tool"
    assert data["retrieved_context"] == ""
    assert data["tool_result"] == "晴，28℃"
    assert "answer" in data
    assert "天气结果" in data["answer"]


def test_chat_tool_user():
    response = client.post(
        "/api/chat",
        json={
            "message": "帮我查一下用户1001的信息",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "tool"
    assert "张三" in data["tool_result"]
    assert "answer" in data
    assert "用户信息" in data["answer"]

    assert "history_length" in meta


def test_chat_tool_unknown_city():
    response = client.post(
        "/api/chat",
        json={
            "message": "帮我查一下火星天气",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "tool"
    assert "暂未收录" in data["tool_result"]

    assert "history_length" in meta


def test_chat_tool_unknown_user():
    response = client.post(
        "/api/chat",
        json={
            "message": "帮我查一下用户9999的信息",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "tool"
    assert "未查询到" in data["tool_result"]

    assert "history_length" in meta


def test_chat_general_with_history():
    response = client.post(
        "/api/chat",
        json={
            "message": "你好啊",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "general"
    assert data["tool_result"] == ""
    assert data["answer"] != ""

    assert meta["retrieved_context"] == ""
    assert "history_length" in meta


def test_chat_knowledge():
    response = client.post(
        "/api/chat",
        json={
            "message": "MySQL是什么？",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "knowledge"
    assert data["tool_result"] == ""
    assert data["answer"] != ""

    assert meta["retrieved_context"] != ""
    assert "history_length" in meta


def test_chat_with_session_id_redis_history():
    session_id = "pytest_session_001"

    from services.session_service import clear_history
    clear_history(session_id)

    response1 = client.post(
        "/api/chat",
        json={
            "session_id": session_id,
            "message": "MySQL是什么？",
            "history": []
        }
    )

    assert response1.status_code == 200

    body1 = response1.json()

    assert body1["code"] == 0
    assert body1["message"] == "success"
    assert body1["meta"]["history_length"] == 0
    assert body1["data"]["answer"] != ""

    response2 = client.post(
        "/api/chat",
        json={
            "session_id": session_id,
            "message": "那 Redis 呢？",
            "history": []
        }
    )

    assert response2.status_code == 200

    body2 = response2.json()

    assert body2["code"] == 0
    assert body2["message"] == "success"
    assert body2["meta"]["history_length"] >= 2
    assert body2["data"]["answer"] != ""


def test_chat_tool_weather():
    response = client.post(
        "/api/chat",
        json={
            "message": "帮我查一下北京天气",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "tool"
    assert data["tool_result"] == "晴，28℃"
    assert data["answer"] != ""

    assert "history_length" in meta


def test_chat_knowledge():
    response = client.post(
        "/api/chat",
        json={
            "message": "MySQL是什么？",
            "history": []
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == 0
    assert body["message"] == "success"

    data = body["data"]
    meta = body["meta"]

    assert data["query_type"] == "knowledge"
    assert data["tool_result"] == ""
    assert data["answer"] != ""

    assert meta["retrieved_context"] != ""
    assert "history_length" in meta