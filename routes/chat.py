from fastapi import APIRouter
from schemas.chat import ChatRequest
import logging

from services.agent_service import run_agent
from services.llm_service import MODEL_NAME
from services.session_service import get_history, append_round
from core.response import success_response
from config import APP_DEBUG

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api",
    tags=["chat"]
)


@router.post("/chat")
async def chat(request: ChatRequest):
    logger.info(
        f"收到聊天请求, message={request.message}, "
        f"session_id={request.session_id}, "
        f"request_history_length={len(request.history)}"
    )

    if request.history:
        history = [
            {
                "role": msg.role,
                "content": msg.content
            }
            for msg in request.history
        ]
        logger.info(f"使用请求中携带的 history, history_length={len(history)}")

    elif request.session_id:
        history = get_history(request.session_id)
        logger.info(f"使用 Redis 中的 history, session_id={request.session_id}, history_length={len(history)}")

    else:
        history = []
        logger.info("本次请求未携带 history，也未提供 session_id，使用空 history")

    result = run_agent(request.message, history)

    if request.session_id:
        append_round(
            session_id=request.session_id,
            user_message=request.message,
            assistant_message=result["answer"]
        )
        logger.info(f"已将本轮对话写入 Redis, session_id={request.session_id}")

    meta = {
        "history_length": len(history)
    }

    if APP_DEBUG:
        meta["retrieved_context"] = result["context"]
        meta["debug_version"] = "day17_config_v1"

    logger.info(
        f"聊天请求处理完成, query_type={result['query_type']}, "
        f"history_length={len(history)}, has_session_id={request.session_id is not None}"
    )

    return success_response(
        data={
            "answer": result["answer"],
            "model": MODEL_NAME,
            "tool_result": result["tool_result"],
            "query_type": result["query_type"]
        },
        meta=meta
    )