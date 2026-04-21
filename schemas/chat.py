# 验证环境快照：
# Python 3.12.x
# pydantic 2.x

from typing import List, Optional
from pydantic import BaseModel


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[Message] = []
    session_id: Optional[str] = None