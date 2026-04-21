# 验证环境快照：
# Python 3.12.x

class BusinessException(Exception):
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code