"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_CORS_ORIGINS = (
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    llm_api_key: str | None
    llm_model: str
    dataset_name: str
    cache_path: Path
    max_candidates: int
    top_k: int
    cors_origins: tuple[str, ...]


def parse_cors_origins(raw: str | None) -> tuple[str, ...]:
    """Parse a comma-separated CORS_ORIGINS value. Empty input uses local defaults."""
    if raw is None or not raw.strip():
        return DEFAULT_CORS_ORIGINS

    origins = tuple(
        part.strip().rstrip("/")
        for part in raw.split(",")
        if part.strip()
    )
    return origins or DEFAULT_CORS_ORIGINS


def load_settings() -> Settings:
    env_path = PROJECT_ROOT / ".env"
    example_path = PROJECT_ROOT / ".env.example"

    if not env_path.exists():
        import logging

        logging.getLogger(__name__).warning(
            "Missing %s — copy %s to .env and set LLM_API_KEY. "
            "The app does NOT read .env.example automatically.",
            env_path,
            example_path.name,
        )

    load_dotenv(env_path)

    cache = os.getenv("CACHE_PATH", "data/processed/restaurants.parquet")
    api_key = os.getenv("LLM_API_KEY")

    if api_key and api_key.strip().lower() in {
        "your-api-key-here",
        "your-openai-api-key-here",
    }:
        api_key = None

    return Settings(
        llm_provider=os.getenv("LLM_PROVIDER", "openai").lower(),
        llm_api_key=api_key,
        llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
        dataset_name=os.getenv(
            "DATASET_NAME",
            "ManikaSaini/zomato-restaurant-recommendation",
        ),
        cache_path=PROJECT_ROOT / cache,
        max_candidates=int(os.getenv("MAX_CANDIDATES", "30")),
        top_k=int(os.getenv("TOP_K", "5")),
        cors_origins=parse_cors_origins(os.getenv("CORS_ORIGINS")),
    )


settings = load_settings()
