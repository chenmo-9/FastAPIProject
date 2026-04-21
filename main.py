# 验证环境快照：
# Python 3.12.x
# fastapi 0.115.x+
# uvicorn 0.30.x+
# pydantic 2.x
# openai 1.x
# python-dotenv 1.x
# chromadb 最新版


from dotenv import load_dotenv

import logging

from services.llm_service import MODEL_NAME

from routes.chat import router as chat_router

import services.vector_store_service as vs

from routes.kb import router as kb_router

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from exceptions.custom_exceptions import BusinessException
load_dotenv()

app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

from core.response import error_response

@app.exception_handler(BusinessException)
async def business_exception_handler(request: Request, exc: BusinessException):
    return JSONResponse(
        status_code=exc.code,
        content=error_response(exc.code, exc.message)
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=error_response(500, "服务器内部异常")
    )
app.include_router(chat_router)
app.include_router(kb_router)

# -----------------------------
# 2. Chroma 本地持久化客户端
# -----------------------------


@app.on_event("startup")
async def startup_event():
    vs.init_vector_store()

@app.get("/")
async def root():
    return {
        "message": "Day3 Advanced RAG 服务启动成功",
        "model": MODEL_NAME
    }

