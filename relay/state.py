"""RelayState — single source of truth for the relay pipeline."""

from __future__ import annotations

from pydantic import BaseModel, Field


class RelayState(BaseModel):
    """Pipeline state passed through every workflow step.

    CrewAI Flows require in-place state mutation (self.state.field = value).
    This is a framework convention that overrides our general immutability
    preference.
    """

    # ── Input ────────────────────────────────────────────────────────
    task_id: str = ""
    task_description: str = ""
    task_title: str = ""
    acceptance_criteria: str = ""

    # ── Planning ─────────────────────────────────────────────────────
    plan: str = ""

    # ── Coding ───────────────────────────────────────────────────────
    code_files: list[str] = Field(default_factory=list)

    # ── Testing ──────────────────────────────────────────────────────
    test_results: str = ""
    tests_passing: bool = False

    # ── Review ───────────────────────────────────────────────────────
    review_verdict: str = ""  # "APPROVED" or "REVISE: <feedback>"
    review_feedback: str = ""
    revision_count: int = 0

    # ── Delivery ─────────────────────────────────────────────────────
    branch_name: str = ""
    pr_url: str = ""
    pr_number: int = 0
    merged: bool = False

    # ── Config (set at kickoff) ──────────────────────────────────────
    max_revisions: int = 3
    dry_run: bool = False
    demo: bool = False
    keep_workspace: bool = False
    workspace: str = ""  # temp directory path

    # ── Error tracking ───────────────────────────────────────────────
    error: str = ""
