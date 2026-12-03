from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    # max_length chặn prompt khổng lồ (LLM10 – Unbounded Consumption).
    question: str = Field(min_length=2, max_length=4000, examples=["RAG là gì?"])
    # Danh tính phiên. Trong hệ thật lấy từ token đăng nhập, ở đây truyền thẳng cho dễ demo.
    user_phone: str = Field(default="0901000001", examples=["0901000001"])


class Source(BaseModel):
    file: str
    chunk: int
    score: float
    content: str


class AnswerResponse(BaseModel):
    answer: str
    sources: list[Source]
    blocked: bool = False
    pending_approvals: list[dict] = []
