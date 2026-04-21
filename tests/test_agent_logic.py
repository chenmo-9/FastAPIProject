# 验证环境快照：
# Python 3.12.x
# pytest 最新版

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from services.agent_service import select_tool


def test_select_tool_weather():
    state = {
        "question": "帮我查一下北京天气",
        "query_type": "tool",
        "context": "",
        "tool_name": "",
        "tool_result": "",
        "answer": ""
    }

    result = select_tool(state)

    assert result["tool_name"] == "weather"


def test_select_tool_user_info():
    state = {
        "question": "帮我查一下用户1001的信息",
        "query_type": "tool",
        "context": "",
        "tool_name": "",
        "tool_result": "",
        "answer": ""
    }

    result = select_tool(state)

    assert result["tool_name"] == "user_info"


def test_select_tool_unknown():
    state = {
        "question": "帮我查一下订单状态",
        "query_type": "tool",
        "context": "",
        "tool_name": "",
        "tool_result": "",
        "answer": ""
    }

    result = select_tool(state)

    assert result["tool_name"] == "unknown"