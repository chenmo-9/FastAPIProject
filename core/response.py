# 验证环境快照：
# Python 3.12.x

def success_response(data, message: str = "success", meta: dict | None = None) -> dict:
    response = {
        "code": 0,
        "message": message,
        "data": data
    }

    if meta is not None:
        response["meta"] = meta

    return response

def error_response(code: int, message: str) -> dict:
    return {
        "code": code,
        "message": message,
        "data": None
    }