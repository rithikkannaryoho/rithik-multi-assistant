from typing import List, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(min_length=1, max_length=100)


class Source(BaseModel):
    file: str
    page: Optional[int] = None   # None for Word files, which have no fixed pages


class ChatResponse(BaseModel):
    answer: str
    sources: List[Source]
    session_id: str
    tools_used: List[str] = []