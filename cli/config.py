"""Application settings loaded from environment and optional `.env` file."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 4096
DEFAULT_MAX_TOOL_ROUNDS = 12
DEFAULT_LLM_PROVIDER = "openai"
DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "llama3.1:8b"

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer clearly and concisely unless the user asks for detail."
)


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    openai_api_key: str
    ollama_base_url: str
    ollama_model: str
    model: str
    temperature: float
    max_tokens: int
    max_tool_rounds: int
    system_prompt: str


def load_settings(env_file: Path | None = None) -> Settings:
    """Load `.env` from cwd or given path, then build settings from the environment."""

    load_dotenv(dotenv_path=env_file if env_file is not None else ".env")

    llm_provider = (os.getenv("LLM_PROVIDER") or DEFAULT_LLM_PROVIDER).strip().lower()
    if llm_provider not in ("openai", "ollama"):
        raise ValueError("LLM_PROVIDER must be either 'openai' or 'ollama'.")

    api_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if llm_provider == "openai" and not api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing. Set it in `.env` or in the environment (see `.env.example`).",
        )

    ollama_base_url = (os.getenv("OLLAMA_BASE_URL") or DEFAULT_OLLAMA_BASE_URL).strip()
    ollama_model = (os.getenv("OLLAMA_MODEL") or DEFAULT_OLLAMA_MODEL).strip()

    model = (os.getenv("MODEL") or DEFAULT_MODEL).strip()
    temperature_raw = os.getenv("TEMPERATURE")
    temperature = DEFAULT_TEMPERATURE if temperature_raw is None else float(temperature_raw)
    max_tokens_raw = os.getenv("MAX_TOKENS")
    max_tokens = DEFAULT_MAX_TOKENS if max_tokens_raw is None else int(max_tokens_raw)
    max_tool_rounds_raw = os.getenv("MAX_TOOL_ROUNDS")
    max_tool_rounds = (
        DEFAULT_MAX_TOOL_ROUNDS if max_tool_rounds_raw is None else int(max_tool_rounds_raw)
    )
    system_prompt = (os.getenv("SYSTEM_PROMPT") or DEFAULT_SYSTEM_PROMPT).strip()

    return Settings(
        llm_provider=llm_provider,
        openai_api_key=api_key,
        ollama_base_url=ollama_base_url,
        ollama_model=ollama_model,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        max_tool_rounds=max_tool_rounds,
        system_prompt=system_prompt,
    )
