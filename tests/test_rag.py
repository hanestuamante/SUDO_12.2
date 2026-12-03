from pathlib import Path

from app.config import Settings
from app.rag.agent import RAGAgent


def test_agent_finds_relevant_document(tmp_path: Path):
    (tmp_path / "demo.txt").write_text("Hà Nội là thủ đô của Việt Nam.", encoding="utf-8")
    agent = RAGAgent(Settings(data_dir=tmp_path, top_k=1, openai_api_key=None))

    result = agent.ask("Thủ đô Việt Nam là gì?")

    assert "Hà Nội" in result["answer"]
    assert result["sources"][0]["file"].endswith("demo.txt")


def test_agent_reports_missing_information(tmp_path: Path):
    (tmp_path / "demo.txt").write_text("Tài liệu nói về Python.", encoding="utf-8")
    agent = RAGAgent(Settings(data_dir=tmp_path, openai_api_key=None))

    result = agent.ask("Sao Hỏa có bao nhiêu vệ tinh?")

    assert result["sources"] == []
    assert "Không tìm thấy" in result["answer"]

