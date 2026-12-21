"""Unified LLM Provider Adapter supporting Gemini, OpenAI-compatible APIs, Ollama, and Grounded Local mode."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from ..config import settings

logger = logging.getLogger(__name__)


async def call_llm(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    timeout_seconds: float = 35.0,
) -> tuple[str | None, str]:
    """
    Call the configured LLM provider.
    Returns (response_text_or_None, provider_used).
    If provider is grounded_local or external call fails, returns (None, "grounded_local")
    so the caller seamlessly uses the deterministic grounded synthesis engine.
    """
    provider = settings.effective_provider()
    if provider == "grounded_local":
        return None, "grounded_local"

    try:
        if provider == "gemini" and settings.gemini_api_key:
            text = await _call_gemini(system_prompt, user_prompt, temperature, timeout_seconds)
            return text, f"gemini:{settings.gemini_model}"

        if provider == "openai" and settings.openai_api_key:
            text = await _call_openai(system_prompt, user_prompt, temperature, timeout_seconds)
            return text, f"openai:{settings.openai_model}"

        if provider == "ollama":
            text = await _call_ollama(system_prompt, user_prompt, temperature, timeout_seconds)
            return text, f"ollama:{settings.ollama_model}"
    except Exception as exc:
        logger.warning("External LLM provider '%s' failed (%s); falling back to grounded_local.", provider, exc)

    return None, "grounded_local"


async def _call_gemini(
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    timeout_seconds: float,
) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
    )
    payload: dict[str, Any] = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": 2048},
    }
    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates") or []
        parts = candidates[0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts).strip()


async def _call_openai(
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    timeout_seconds: float,
) -> str:
    base = settings.openai_base_url.rstrip("/")
    url = f"{base}/chat/completions"
    headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
    payload = {
        "model": settings.openai_model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()


async def _call_ollama(
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    timeout_seconds: float,
) -> str:
    base = settings.ollama_base_url.rstrip("/")
    url = f"{base}/api/chat"
    payload = {
        "model": settings.ollama_model,
        "stream": False,
        "options": {"temperature": temperature},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"].strip()
