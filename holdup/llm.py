"""Free-tier LLM client (OpenAI-compatible: Groq, Gemini, local Ollama) with usage tracking."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass

import requests

PROVIDERS = {
    # name: (base URL, default model, API key variable)
    "groq": ("https://api.groq.com/openai/v1", "openai/gpt-oss-120b", "GROQ_API_KEY"),
    "gemini": (
        "https://generativelanguage.googleapis.com/v1beta/openai",
        "gemini-3.8-flash",
        "GEMINI_API_KEY",
    ),
    "ollama": ("http://localhost:11434/v1", "llama3.1:8b", ""),
}


class LLMError(RuntimeError):
    pass


@dataclass
class Usage:
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    seconds: float = 0.0


def parse_object(text: object) -> dict:
    """Return the first JSON object in a reply, ignoring code fences or chatter around it."""

    if isinstance(text, str):
        decoder = json.JSONDecoder()
        start = text.find("{")
        while start != -1:
            try:
                return decoder.raw_decode(text, start)[0]
            except json.JSONDecodeError:
                start = text.find("{", start + 1)
    raise LLMError("Model did not return valid JSON. Try again.")


class LLM:
    def __init__(self, provider: str | None = None, model: str | None = None, api_key: str | None = None):
        self.provider = (provider or os.getenv("LLM_PROVIDER") or "groq").lower()
        if self.provider not in PROVIDERS:
            raise LLMError(f"Unknown provider: {self.provider}")
        self.base_url, default_model, key_var = PROVIDERS[self.provider]
        self.model = model or os.getenv("LLM_MODEL") or default_model
        self.api_key = api_key or (os.getenv(key_var) if key_var else "") or ""
        if key_var and not self.api_key:
            raise LLMError(f"Set {key_var} (a free-tier key) to use {self.provider}.")
        self.usage = Usage()

    def json(self, system: str, user: str) -> dict:
        payload = {
            "model": self.model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }
        if self.provider == "groq" and "gpt-oss" in self.model:
            payload["reasoning_effort"] = "medium"  # enough to connect evidence across files; a run stays under ~5k tokens
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        started = time.monotonic()
        for attempt in range(3):
            try:
                response = requests.post(
                    f"{self.base_url}/chat/completions", json=payload, headers=headers, timeout=120
                )
            except requests.RequestException as exc:
                raise LLMError(f"Could not reach {self.provider}: {exc}") from exc
            if response.status_code != 429 or attempt == 2:
                break
            # Free tiers cap tokens per minute; wait as told and retry.
            try:
                wait = float(response.headers.get("retry-after", 20))
            except ValueError:
                wait = 20.0
            time.sleep(min(wait, 60))
        if response.status_code != 200:
            raise LLMError(f"{self.provider} returned {response.status_code}: {response.text[:300]}")
        try:
            body = response.json()
            text = body["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"Unexpected response from {self.provider}") from exc
        used = body.get("usage") or {}
        self.usage.calls += 1
        self.usage.prompt_tokens += used.get("prompt_tokens", 0)
        self.usage.completion_tokens += used.get("completion_tokens", 0)
        self.usage.seconds += time.monotonic() - started
        return parse_object(text)
