"""LLM client setup for CrewAI agents."""

from __future__ import annotations

from crewai import LLM

from relay.config import LLM_MAX_TOKENS, LLM_MODEL, LLM_TEMPERATURE

llm = LLM(
    model=LLM_MODEL,
    temperature=LLM_TEMPERATURE,
    max_tokens=LLM_MAX_TOKENS,
    max_retries=3,
    timeout=60.0,
)
