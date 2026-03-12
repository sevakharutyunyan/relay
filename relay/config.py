"""Configuration — all settings driven by environment variables."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

# ── LLM ──────────────────────────────────────────────────────────────────
LLM_MODEL: str = os.getenv("RELAY_MODEL", "openai/gpt-4o")

# ── Notion ────────────────────────────────────────────────────────────────
NOTION_API_TOKEN: str = os.getenv("NOTION_API_TOKEN", "")
NOTION_DATABASE_ID: str = os.getenv("NOTION_DATABASE_ID", "")

# ── GitHub ────────────────────────────────────────────────────────────────
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO: str = os.getenv("GITHUB_REPO", "")
