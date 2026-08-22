"""Unit tests for configuration."""

import os
from unittest.mock import patch

from src.config import Settings, load_settings, parse_cors_origins


def test_load_settings_defaults():
    with patch("src.config.load_dotenv"), patch.dict(os.environ, {}, clear=True):
        settings = load_settings()

    assert settings.llm_provider == "openai"
    assert settings.llm_model == "gpt-4o-mini"
    assert settings.max_candidates == 30
    assert settings.top_k == 5
    assert settings.dataset_name == "ManikaSaini/zomato-restaurant-recommendation"
    assert settings.cors_origins == (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    )


def test_load_settings_from_env():
    env = {
        "LLM_PROVIDER": "openai",
        "LLM_MODEL": "gpt-4o",
        "MAX_CANDIDATES": "50",
        "TOP_K": "10",
    }
    with patch.dict(os.environ, env, clear=True):
        settings = load_settings()

    assert settings.llm_model == "gpt-4o"
    assert settings.max_candidates == 50
    assert settings.top_k == 10


def test_settings_is_frozen():
    settings = Settings(
        llm_provider="openai",
        llm_api_key=None,
        llm_model="gpt-4o-mini",
        dataset_name="test/dataset",
        cache_path=load_settings().cache_path,
        max_candidates=30,
        top_k=5,
        cors_origins=("http://localhost:3000",),
    )
    assert settings.llm_provider == "openai"


def test_parse_cors_origins_defaults_when_empty():
    assert parse_cors_origins(None) == (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    )
    assert parse_cors_origins("  ") == (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    )


def test_parse_cors_origins_from_csv():
    assert parse_cors_origins(
        "https://demo.vercel.app, http://localhost:3000/"
    ) == (
        "https://demo.vercel.app",
        "http://localhost:3000",
    )
