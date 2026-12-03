import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from app.security.profiles import DefenseConfig, get_profile

load_dotenv()


@dataclass(frozen=True)
class Settings:
    data_dir: Path = Path(os.getenv("DATA_DIR", "data/documents"))
    top_k: int = int(os.getenv("TOP_K", "3"))
    # Backend LLM: "sim" (LLM mô phỏng worst-case, chạy offline) hoặc "openai"
    # (mọi endpoint tương thích OpenAI: OpenAI, Groq, OpenRouter, Ollama...).
    llm_backend: str = os.getenv("LLM_BACKEND", "sim")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    openai_base_url: str | None = os.getenv("OPENAI_BASE_URL") or None
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    db_path: str = os.getenv("DB_PATH", ":memory:")
    max_agent_steps: int = int(os.getenv("MAX_AGENT_STEPS", "5"))
    defense: DefenseConfig = field(
        default_factory=lambda: get_profile(os.getenv("DEFENSE_PROFILE", "baseline"))
    )
