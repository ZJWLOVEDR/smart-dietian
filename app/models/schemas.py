from typing import Optional

from pydantic import BaseModel

# --- 1. 数据模型 ---
class ChatRequest(BaseModel):
    message: Optional[str] = None
    image_url: Optional[str] = None
    thread_id: str
