# 验证环境快照：
# Python 3.12.x
# langgraph 最新版

from typing import TypedDict
from langgraph.graph import StateGraph, END


class AgentState(TypedDict):
    question: str
    query_type: str
    tool_result: str
    answer: str


# 1. 一个最小工具函数
def get_weather(city: str) -> str:
    fake_weather_data = {
        "北京": "晴，28℃",
        "上海": "小雨，24℃",
        "广州": "多云，31℃"
    }
    return fake_weather_data.get(city, f"{city} 的天气信息暂未收录")


# 2. 分类节点
def classify_question(state: AgentState) -> AgentState:
    question = state["question"]

    if "天气" in question:
        query_type = "tool"
    elif any(keyword in question for keyword in ["什么", "介绍", "作用", "用途", "原理", "MySQL", "Redis", "FastAPI", "RAG"]):
        query_type = "knowledge"
    else:
        query_type = "general"

    print(f"[classify_question] 分类结果: {query_type}")

    return {
        **state,
        "query_type": query_type
    }


# 3. RAG 节点（先用假逻辑）
def rag_answer(state: AgentState) -> AgentState:
    print("[rag_answer] 进入知识库回答节点")

    return {
        **state,
        "answer": f"这是知识库问题，应该走 RAG：{state['question']}"
    }


# 4. 普通回答节点
def normal_answer(state: AgentState) -> AgentState:
    print("[normal_answer] 进入普通回答节点")

    return {
        **state,
        "answer": f"这是普通问题，直接回答：{state['question']}"
    }


# 5. 工具节点
def weather_tool_answer(state: AgentState) -> AgentState:
    print("[weather_tool_answer] 进入工具调用节点")

    question = state["question"]

    if "北京" in question:
        city = "北京"
    elif "上海" in question:
        city = "上海"
    elif "广州" in question:
        city = "广州"
    else:
        city = "未知城市"

    tool_result = get_weather(city)

    answer = f"我帮你查到的天气结果是：{tool_result}"

    return {
        **state,
        "tool_result": tool_result,
        "answer": answer
    }


# 6. 路由函数
def route_by_query_type(state: AgentState) -> str:
    return state["query_type"]


# 7. 构建图
graph = StateGraph(AgentState)

graph.add_node("classify", classify_question)
graph.add_node("rag", rag_answer)
graph.add_node("normal", normal_answer)
graph.add_node("tool", weather_tool_answer)

graph.set_entry_point("classify")

graph.add_conditional_edges(
    "classify",
    route_by_query_type,
    {
        "knowledge": "rag",
        "general": "normal",
        "tool": "tool"
    }
)

graph.add_edge("rag", END)
graph.add_edge("normal", END)
graph.add_edge("tool", END)

app = graph.compile()


if __name__ == "__main__":
    result1 = app.invoke({
        "question": "MySQL是什么？",
        "query_type": "",
        "tool_result": "",
        "answer": ""
    })
    print("result1 =", result1)

    print("-" * 50)

    result2 = app.invoke({
        "question": "你好啊",
        "query_type": "",
        "tool_result": "",
        "answer": ""
    })
    print("result2 =", result2)

    print("-" * 50)

    result3 = app.invoke({
        "question": "帮我查一下北京天气",
        "query_type": "",
        "tool_result": "",
        "answer": ""
    })
    print("result3 =", result3)