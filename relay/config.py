"""Configuration constants — all settings driven by environment variables."""

from __future__ import annotations

import os

import structlog
from dotenv import load_dotenv

load_dotenv()

# ── LLM ──────────────────────────────────────────────────────────────
LLM_MODEL: str = os.getenv("RELAY_MODEL", "openai/gpt-4o")
LLM_TEMPERATURE: float = float(os.getenv("RELAY_TEMPERATURE", "0.1"))
LLM_MAX_TOKENS: int = int(os.getenv("RELAY_MAX_TOKENS", "16384"))

# ── Pipeline ─────────────────────────────────────────────────────────
MAX_REVISIONS: int = int(os.getenv("RELAY_MAX_REVISIONS", "3"))
MAX_AGENT_ITERATIONS: int = int(os.getenv("RELAY_MAX_ITERATIONS", "15"))

# ── Jira ─────────────────────────────────────────────────────────────
JIRA_URL: str = os.getenv("JIRA_URL", "")
JIRA_EMAIL: str = os.getenv("JIRA_EMAIL", "")
JIRA_API_TOKEN: str = os.getenv("JIRA_API_TOKEN", "")
JIRA_PROJECT: str = os.getenv("RELAY_JIRA_PROJECT", "PROJ")
JIRA_READY_STATUS: str = os.getenv("RELAY_JIRA_READY_STATUS", "Ready for AI")

# ── GitHub ───────────────────────────────────────────────────────────
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO: str = os.getenv("GITHUB_REPO", "")

# ── Shell sandbox ────────────────────────────────────────────────────
SHELL_ALLOWED_COMMANDS: frozenset[str] = frozenset(
    {"python", "pytest", "pip", "cat", "ls", "echo", "git"}
)
SHELL_TIMEOUT: int = int(os.getenv("RELAY_SHELL_TIMEOUT", "30"))

# ── Polling ──────────────────────────────────────────────────────────
DEFAULT_POLL_INTERVAL: int = int(os.getenv("RELAY_POLL_INTERVAL", "60"))

# ── Logging ──────────────────────────────────────────────────────────
LOG_LEVEL: str = os.getenv("RELAY_LOG_LEVEL", "INFO")

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer()
        if os.getenv("RELAY_LOG_FORMAT") != "json"
        else structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(
        structlog.get_level_from_name(LOG_LEVEL)
    ),
)

log: structlog.stdlib.BoundLogger = structlog.get_logger()
