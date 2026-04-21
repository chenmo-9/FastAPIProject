# =========================
# General Path Prompts
# =========================

GENERAL_SYSTEM_PROMPT = "你是一个简洁、友好的 AI 助手。"


# =========================
# RAG Path Prompts
# =========================

RAG_SYSTEM_PROMPT = "你是一个基于资料回答问题的 AI 助手。请优先根据提供的资料回答，如果资料不足，请明确说明。"

RAG_USER_PROMPT_TEMPLATE = """请基于以下资料回答问题。

资料：
{context}

用户问题：
{question}
"""


def build_rag_user_prompt(context: str, question: str) -> str:
    return RAG_USER_PROMPT_TEMPLATE.format(
        context=context,
        question=question
    )