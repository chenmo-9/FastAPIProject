# 验证环境快照：
# Python 3.12.x
# langgraph 最新版

from typing import TypedDict

from langgraph.graph import StateGraph, END
from tools.weather_tool import get_weather
from services.llm_service import generate_answer
import services.vector_store_service as vs
from config import TOP_K
from tools.user_tool import get_user_info

from tools.weather_tool import get_weather
from tools.user_tool import get_user_info
import logging
from core.constants import (
    QUERY_TYPE_KNOWLEDGE,
    QUERY_TYPE_GENERAL,
    QUERY_TYPE_TOOL,
    TOOL_WEATHER,
    TOOL_USER_INFO,
    TOOL_UNKNOWN,
)

from core.prompts import (
    RAG_SYSTEM_PROMPT,
    GENERAL_SYSTEM_PROMPT,
    build_rag_user_prompt,
)
logger = logging.getLogger(__name__)

TOOLS = {
    TOOL_WEATHER: get_weather,
    TOOL_USER_INFO: get_user_info
}

class AgentState(TypedDict):
    question: str
    history: list
    query_type: str
    context: str
    tool_name: str
    tool_result: str
    answer: str

def classify_question(state: AgentState) -> AgentState:
    question = state["question"]

    logger.info(f"收到问题: {question}")

    if "天气" in question or "用户" in question:
        query_type = QUERY_TYPE_TOOL
    elif any(keyword in question for keyword in ["什么", "介绍", "作用", "用途", "原理", "MySQL", "Redis", "FastAPI", "RAG"]):
        query_type = QUERY_TYPE_KNOWLEDGE
    else:
        query_type = QUERY_TYPE_GENERAL

    logger.info(f"分类结果: {query_type}")

    return {
        **state,
        "query_type": query_type
    }


def build_messages(system_prompt: str, history: list, current_message: str) -> list:
    logger.info(
        f"开始构建 messages, history_length={len(history)}, "
        f"current_message_length={len(current_message)}"
    )

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    for msg in history:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    messages.append({
        "role": "user",
        "content": current_message
    })

    logger.info(f"messages 构建完成, message_count={len(messages)}")
    return messages



def rag_answer(state: AgentState) -> AgentState:
    logger.info("进入知识库回答节点")

    retrieved_docs = vs.retrieve_context(state["question"], top_k=TOP_K)
    logger.info(f"检索到文档数量: {len(retrieved_docs)}")

    if not retrieved_docs:
        context = "未检索到相关资料。"
        logger.warning(f"未检索到相关文档, question={state['question']}")
    else:
        context = "\n".join([doc["content"] for doc in retrieved_docs])

    logger.info(
        f"RAG context 构建完成, context_length={len(context)}, "
        f"question={state['question']}"
    )

    current_message = build_rag_user_prompt(
        context=context,
        question=state["question"]
    )

    messages = build_messages(
        system_prompt=RAG_SYSTEM_PROMPT,
        history=state["history"],
        current_message=current_message
    )

    answer = generate_answer(messages)
    logger.info("大模型回答完成")

    return {
        **state,
        "context": context,
        "tool_result": "",
        "answer": answer
    }






def general_answer(state: AgentState) -> AgentState:
    logger.info("进入普通回答节点")

    messages = build_messages(
        system_prompt=GENERAL_SYSTEM_PROMPT,
        history=state["history"],
        current_message=state["question"]
    )

    answer = generate_answer(messages)
    logger.info("大模型回答完成")

    return {
        **state,
        "context": "",
        "tool_result": "",
        "answer": answer
    }



def select_tool(state: AgentState) -> AgentState:
    question = state["question"]

    logger.info(f"开始选择工具, question={question}")

    if "天气" in question:
        tool_name = TOOL_WEATHER
    elif "用户" in question:
        tool_name = TOOL_USER_INFO
    else:
        tool_name = TOOL_UNKNOWN

    logger.info(f"选中的工具: {tool_name}")

    return {
        **state,
        "tool_name": tool_name
    }



def tool_answer(state: AgentState) -> AgentState:
    logger.info("进入工具执行节点")

    state = select_tool(state)

    question = state["question"]
    tool_name = state["tool_name"]

    if tool_name == TOOL_WEATHER:
        if "北京" in question:
            param = "北京"
        elif "上海" in question:
            param = "上海"
        elif "广州" in question:
            param = "广州"
        else:
            param = "未知城市"
            logger.warning(f"weather 工具未识别到明确城市, question={question}")
        tool_func = TOOLS.get(tool_name)
        tool_result = tool_func(param) if tool_func else "未找到天气工具"
        answer = f"我帮你查到的天气结果是：{tool_result}"
        logger.info(f"weather 工具参数解析完成, city={param}")



    elif tool_name == TOOL_USER_INFO:

        if "1001" in question:

            param = "1001"

        elif "1002" in question:

            param = "1002"

        elif "1003" in question:

            param = "1003"

        else:

            param = "未知用户"

            logger.warning(f"user_info 工具未识别到明确用户ID, question={question}")

        tool_func = TOOLS.get(tool_name)

        tool_result = tool_func(param) if tool_func else "未找到用户信息工具"

        logger.info(f"user_info 工具参数解析完成, user_id={param}")

    else:
        tool_result = "未匹配到合适的工具"
        answer = "当前未找到可以处理该问题的工具。"

    logger.info(f"tool_name={tool_name}, tool_result={tool_result}")

    return {
        **state,
        "context": "",
        "tool_result": tool_result,
        "answer": answer
    }



def route_by_query_type(state: AgentState) -> str:
    return state["query_type"]


graph = StateGraph(AgentState)

graph.add_node("classify", classify_question)
graph.add_node("rag", rag_answer)
graph.add_node("general", general_answer)
graph.add_node("tool", tool_answer)

graph.set_entry_point("classify")

graph.add_conditional_edges(
    "classify",
    route_by_query_type,
    {
        "knowledge": "rag",
        "general": "general",
        "tool": "tool"
    }
)

graph.add_edge("rag", END)
graph.add_edge("general", END)
graph.add_edge("tool", END)
agent_app = graph.compile()


def run_agent(question: str, history: list) -> dict:
    result = agent_app.invoke({
        "question": question,
        "history": history,
        "query_type": "",
        "context": "",
        "tool_name": "",
        "tool_result": "",
        "answer": ""
    })
    return result

if __name__ == "__main__":
    result1 = run_agent("MySQL是什么？")
    print("result1 =", result1)

    print("-" * 50)

    result2 = run_agent("你好啊")
    print("result2 =", result2)