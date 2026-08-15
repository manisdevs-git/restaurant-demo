"""Unit tests for multi-provider LLM client."""

from dataclasses import replace
from unittest.mock import patch

import pytest

from src.config import settings
from src.llm.client import LLMError, _split_messages, generate_recommendation_json


def test_split_messages_combines_system_and_user():
    messages = [
        {"role": "system", "content": "You are helpful."},
        {"role": "user", "content": "First question"},
        {"role": "user", "content": "Second question"},
    ]

    contents, system_instruction = _split_messages(messages)

    assert system_instruction == "You are helpful."
    assert "First question" in contents
    assert "Second question" in contents


def test_generate_recommendation_json_openai():
    payload = {"summary": "Great picks", "recommendations": []}

    with patch("src.llm.client.settings", replace(settings, llm_provider="openai")), patch(
        "src.llm.client._call_openai",
        return_value=payload,
    ):
        result = generate_recommendation_json([{"role": "user", "content": "test"}])

    assert result == payload


def test_generate_recommendation_json_google():
    payload = {"summary": "Gemini picks", "recommendations": []}

    with patch("src.llm.client.settings", replace(settings, llm_provider="google")), patch(
        "src.llm.client._call_google",
        return_value=payload,
    ):
        result = generate_recommendation_json([{"role": "user", "content": "test"}])

    assert result == payload


def test_generate_recommendation_json_unsupported_provider():
    with patch("src.llm.client.settings", replace(settings, llm_provider="anthropic")):
        with pytest.raises(LLMError, match="Unsupported LLM provider"):
            generate_recommendation_json([{"role": "user", "content": "test"}])
