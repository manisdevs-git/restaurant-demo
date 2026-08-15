"""LLM API client."""

from __future__ import annotations

import json
import logging
import time
from typing import Any

from openai import APIConnectionError, APITimeoutError, OpenAI, RateLimitError

from src.config import settings

logger = logging.getLogger(__name__)

LLM_TIMEOUT_SECONDS = 30.0
LLM_MAX_RETRIES = 2
LLM_RETRY_BACKOFF_SECONDS = 1.0

SUPPORTED_PROVIDERS = {"openai", "google", "gemini"}


class LLMError(Exception):
    """Raised when the LLM provider fails after retries."""

    def __init__(self, message: str, raw_content: str | None = None):
        super().__init__(message)
        self.raw_content = raw_content


def _extract_json_content(content: str) -> dict[str, Any]:
    try:
        return json.loads(content)
    except json.JSONDecodeError as exc:
        raise LLMError("LLM returned invalid JSON", raw_content=content) from exc


def _split_messages(messages: list[dict[str, str]]) -> tuple[str, str | None]:
    user_parts: list[str] = []
    system_instruction: str | None = None

    for message in messages:
        role = message.get("role")
        content = message.get("content", "")
        if role == "system":
            system_instruction = content
        elif role == "user":
            user_parts.append(content)

    return "\n\n".join(user_parts), system_instruction


def _call_openai(messages: list[dict[str, str]]) -> dict[str, Any]:
    if not settings.llm_api_key:
        raise LLMError("LLM API key is not configured")

    client = OpenAI(api_key=settings.llm_api_key, timeout=LLM_TIMEOUT_SECONDS)
    response = client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.2,
    )

    content = response.choices[0].message.content
    if not content:
        raise LLMError("LLM returned empty content")

    return _extract_json_content(content)


def _call_google(messages: list[dict[str, str]]) -> dict[str, Any]:
    if not settings.llm_api_key:
        raise LLMError("LLM API key is not configured")

    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise LLMError(
            "Google Gemini support requires the google-genai package. "
            "Install with: pip install google-genai"
        ) from exc

    contents, system_instruction = _split_messages(messages)
    client = genai.Client(api_key=settings.llm_api_key)

    config_kwargs: dict[str, Any] = {
        "temperature": 0.2,
        "response_mime_type": "application/json",
    }
    if system_instruction:
        config_kwargs["system_instruction"] = system_instruction

    try:
        response = client.models.generate_content(
            model=settings.llm_model,
            contents=contents,
            config=types.GenerateContentConfig(**config_kwargs),
        )
    except Exception as exc:
        raise LLMError(f"Google Gemini request failed: {exc}") from exc

    content = response.text
    if not content:
        raise LLMError("LLM returned empty content")

    return _extract_json_content(content)


def _dispatch_provider_call(messages: list[dict[str, str]]) -> dict[str, Any]:
    provider = settings.llm_provider.lower()

    if provider == "openai":
        return _call_openai(messages)
    if provider in {"google", "gemini"}:
        return _call_google(messages)

    raise LLMError(f"Unsupported LLM provider: {settings.llm_provider}")


def generate_recommendation_json(messages: list[dict[str, str]]) -> dict[str, Any]:
    """Call the configured LLM provider and return parsed JSON."""
    provider = settings.llm_provider.lower()
    if provider not in SUPPORTED_PROVIDERS:
        raise LLMError(f"Unsupported LLM provider: {settings.llm_provider}")

    retryable = (LLMError,)
    if provider == "openai":
        retryable = (APITimeoutError, APIConnectionError, RateLimitError, LLMError)

    last_error: Exception | None = None

    for attempt in range(LLM_MAX_RETRIES + 1):
        try:
            return _dispatch_provider_call(messages)
        except retryable as exc:
            last_error = exc
            logger.warning("LLM attempt %d failed: %s", attempt + 1, exc)
            if attempt < LLM_MAX_RETRIES:
                time.sleep(LLM_RETRY_BACKOFF_SECONDS * (2**attempt))

    if isinstance(last_error, LLMError):
        raise last_error
    raise LLMError(str(last_error) if last_error else "LLM request failed")
