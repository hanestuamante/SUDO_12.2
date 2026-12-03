from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.config import Settings
from app.rag import RAGAgent
from app.schemas import AnswerResponse, QuestionRequest


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.agent = RAGAgent(Settings())
    yield


app = FastAPI(title="Simple RAG API", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "documents": len(app.state.agent.documents)}


@app.post("/ask", response_model=AnswerResponse)
def ask(payload: QuestionRequest):
    if not app.state.agent.documents:
        raise HTTPException(status_code=503, detail="Chưa có tài liệu trong DATA_DIR")
    return app.state.agent.ask(payload.question)


@app.post("/reload")
def reload_documents():
    app.state.agent = RAGAgent(Settings())
    return {"status": "reloaded", "documents": len(app.state.agent.documents)}

