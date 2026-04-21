
# 验证环境快照：
# Python 3.12.x
# fastapi 0.115.x+
# uvicorn 0.30.x+

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()


# 1. 自定义业务异常
class BusinessException(Exception):
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code


# 2. 全局处理业务异常
@app.exception_handler(BusinessException)
async def business_exception_handler(request: Request, exc: BusinessException):
    return JSONResponse(
        status_code=exc.code,
        content={
            "error_type": "business_error",
            "message": exc.message
        }
    )


# 3. 全局处理普通异常
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error_type": "server_error",
            "message": "服务器内部异常"
        }
    )


# 4. 正常接口
@app.get("/ok")
async def ok():
    return {
        "message": "接口正常"
    }


# 5. 触发业务异常
@app.get("/business-error")
async def business_error():
    raise BusinessException("这是一个业务异常示例", code=400)


# 6. 触发系统异常
@app.get("/system-error")
async def system_error():
    x = 1 / 0
    return {"x": x}