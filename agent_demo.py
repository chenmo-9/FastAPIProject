# 验证环境快照：
# Python 3.12.x
# langgraph 最新版

from typing import TypedDict
from langgraph.graph import StateGraph, END


# 1. 定义共享状态
class AgentState(TypedDict):
    question: str
    query_type: str
    answer: str


# 2. 分类节点
def classify_question(state: AgentState) -> AgentState:
    question = state["question"]

    keywords = ["什么", "介绍", "作用", "用途", "原理", "MySQL", "Redis", "FastAPI", "RAG"]

    if any(keyword in question for keyword in keywords):
        query_type = "knowledge"
    else:
        query_type = "general"

    print(f"[classify_question] 分类结果: {query_type}")

    return {
        **state,
        "query_type": query_type
    }


# 3. RAG 节点
def rag_answer(state: AgentState) -> AgentState:
    print("[rag_answer] 进入知识库回答节点")

    return {
        **state,
        "answer": f"这是一个知识库问题，应该走 RAG 流程：{state['question']}"
    }


# 4. 普通回答节点
def normal_answer(state: AgentState) -> AgentState:
    print("[normal_answer] 进入普通回答节点")

    return {
        **state,
        "answer": f"这是一个普通问题，直接回答：{state['question']}"
    }


# 5. 路由函数
def route_by_query_type(state: AgentState) -> str:
    return state["query_type"]


# 6. 构建图
graph = StateGraph(AgentState)

graph.add_node("classify", classify_question)
graph.add_node("rag", rag_answer)
graph.add_node("normal", normal_answer)

graph.set_entry_point("classify")

graph.add_conditional_edges(
    "classify",
    route_by_query_type,
    {
        "knowledge": "rag",
        "general": "normal"
    }
)

graph.add_edge("rag", END)
graph.add_edge("normal", END)

app = graph.compile()


# 7. 测试
if __name__ == "__main__":
    result1 = app.invoke({
        "question": "MySQL是什么？",
        "query_type": "",
        "answer": ""
    })
    print("result1 =", result1)

    print("-" * 50)

    result2 = app.invoke({
        "question": "你好啊",
        "query_type": "",
        "answer": ""
    })
    print("result2 =", result2)