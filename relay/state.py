"""RelayState — shared state for the relay pipeline flow."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class RelayState(BaseModel):
    """Pipeline state passed through every flow step.

    CrewAI Flows require in-place mutation (self.state.field = value).
    This is a documented framework convention.
    """

    # ── Input ────────────────────────────────────────────────────────────
    task_id: str = ""
    task: str = ""              # full task text fetched from Notion

    # ── Planning ─────────────────────────────────────────────────────────
    plan: str = ""              # markdown plan produced by PlannerCrew

    # ── Development ──────────────────────────────────────────────────────
    code_files: list[str] = Field(default_factory=list)  # paths written
    test_results: str = ""      # pytest stdout from qa_engineer
    tests_passing: bool = False

    # ── Review loop ──────────────────────────────────────────────────────
    review_verdict: Literal["approved", "revise"] = "revise"
    review_feedback: str = ""
    revision_count: int = 0

    # ── Delivery ─────────────────────────────────────────────────────────
    workspace: str = ""     # absolute path to the cloned tmp repo
    pr_url: str = ""
