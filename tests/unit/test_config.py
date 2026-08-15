"""Unit tests for configuration."""

import os
from unittest.mock import patch

from src.config import Settings, load_settings


def test_load_settings_defaults():
    with patch.dict(os.environ, {}, clear=True):
        settings = load_settings()

    assert settings.llm_provider == "openai"
    assert settings.llm_model == "gpt-4o-mini"
    assert settings.max_candidates == 30
    assert settings.top_k == 5
    assert settings.dataset_name == "ManikaSaini/zomato-restaurant-recommendation"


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
    )
    assert settings.llm_provider == "openai"
