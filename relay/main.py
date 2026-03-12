"""RelayFlow — orchestrates ArchitectCrew, EngineerCrew, ReviewerCrew, and delivery.

Flow graph:

    read_task  (fetch from Notion + clone repo to tmp workspace)
        │
        ▼
      plan     (ArchitectCrew: explore repo + DeepWiki → implementation plan)
        │
        ▼
    develop_and_review  (loop up to 3x:
        │                 EngineerCrew → code + tests
        │                 ReviewerCrew → verdict + feedback)
        ▼
     deliver   (git branch + commit + push + PR + Notion update + cleanup)

"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile

from crewai.flow.flow import Flow, listen, start
from mcp import StdioServerParameters
from crewai_tools import MCPServerAdapter

from relay.config import GITHUB_REPO, GITHUB_TOKEN
from relay.crews.architect_crew.crew import ArchitectCrew
from relay.crews.engineer_crew.crew import EngineerCrew
from relay.crews.reviewer_crew.crew import ReviewerCrew, ReviewVerdict
from relay.state import RelayState
from relay.tools.deepwiki import deepwiki_adapter

_SHELL_SERVER = StdioServerParameters(
    command="python",
    args=["-m", "relay.mcp_servers.shell_server"],
)

_MAX_REVISIONS = 3


class RelayFlow(Flow[RelayState]):

    @start()
    def read_task(self) -> None:
        """Fetch task details from Notion, then clone the repo to a temp workspace."""
        from relay.mcp_servers.notion_server import get_task, transition_task

        # Fetch task from Notion
        data = json.loads(get_task(self.state.task_id))
        self.state.task = f"{data['title']}\n\n{data['description']}"
        transition_task(self.state.task_id, "In Progress")

        # Clone repo to temp workspace
        workspace = tempfile.mkdtemp(prefix="relay_")
        repo_url = f"https://{GITHUB_TOKEN}@github.com/{GITHUB_REPO}.git"
        subprocess.run(
            ["git", "clone", "--depth=1", repo_url, "."],
            cwd=workspace,
            check=True,
            capture_output=True,
        )
        self.state.workspace = workspace
        os.environ["RELAY_WORKSPACE"] = workspace

    @listen(read_task)
    def plan(self) -> None:
        """Run ArchitectCrew — explores the repo and produces a plan with DeepWiki."""
        with deepwiki_adapter() as dw_tools:
            arch = ArchitectCrew()
            arch.deepwiki_tools = dw_tools
            result = arch.crew().kickoff(
                inputs={"task": self.state.task, "workspace": self.state.workspace}
            )
        self.state.plan = result.raw

    @listen(plan)
    def develop_and_review(self) -> None:
        """Loop: EngineerCrew codes + tests, ReviewerCrew checks, up to 3 iterations."""
        while self.state.revision_count < _MAX_REVISIONS:
            # --- engineer ---
            with MCPServerAdapter(_SHELL_SERVER) as shell_tools:
                eng = EngineerCrew()
                eng.shell_tools = list(shell_tools)
                eng.crew().kickoff(
                    inputs={
                        "plan": self.state.plan,
                        "workspace": self.state.workspace,
                        "review_feedback": self.state.review_feedback,
                    }
                )

            # --- reviewer ---
            with deepwiki_adapter() as dw_tools:
                rev = ReviewerCrew()
                rev.deepwiki_tools = dw_tools
                review_result = rev.crew().kickoff(
                    inputs={"plan": self.state.plan, "workspace": self.state.workspace}
                )

            verdict: ReviewVerdict = review_result.pydantic  # type: ignore[assignment]
            self.state.review_verdict = verdict.verdict
            self.state.review_feedback = verdict.feedback
            self.state.revision_count += 1

            if self.state.review_verdict == "approved":
                break

    @listen(develop_and_review)
    def deliver(self) -> None:
        """Create a branch, commit all changes, push, open a PR, update Notion, cleanup."""
        from relay.mcp_servers.github_server import create_pr
        from relay.mcp_servers.notion_server import transition_task, update_task

        workspace = self.state.workspace
        branch = f"relay/{self.state.task_id}"

        # Configure git identity
        subprocess.run(["git", "config", "user.email", "relay@bot.com"], cwd=workspace, check=True)
        subprocess.run(["git", "config", "user.name", "Relay Bot"], cwd=workspace, check=True)

        # Create branch and commit
        subprocess.run(["git", "checkout", "-b", branch], cwd=workspace, check=True)
        subprocess.run(["git", "add", "."], cwd=workspace, check=True)
        result = subprocess.run(
            ["git", "diff", "--cached", "--quiet"], cwd=workspace
        )
        if result.returncode != 0:  # there are staged changes
            task_title = self.state.task.split("\n")[0][:72]
            subprocess.run(
                ["git", "commit", "-m", f"feat: {task_title}"],
                cwd=workspace,
                check=True,
            )

        # Push with token auth
        repo_url = f"https://{GITHUB_TOKEN}@github.com/{GITHUB_REPO}.git"
        subprocess.run(
            ["git", "remote", "set-url", "origin", repo_url], cwd=workspace, check=True
        )
        subprocess.run(["git", "push", "origin", branch], cwd=workspace, check=True)

        # Create PR via GitHub API
        task_title = self.state.task.split("\n")[0][:72]
        pr_data = json.loads(create_pr(branch, task_title))
        self.state.pr_url = pr_data.get("url", "")

        # Update Notion
        transition_task(self.state.task_id, "Done")
        if self.state.pr_url:
            update_task(self.state.task_id, f"PR ready for review: {self.state.pr_url}")

        # Cleanup temp workspace
        shutil.rmtree(workspace, ignore_errors=True)


def kickoff() -> None:
    """Entry point for `crewai run` and `crewai flow kickoff`."""
    flow = RelayFlow()
    flow.kickoff(inputs={"task_id": os.environ.get("RELAY_TASK_ID", "")})


def run() -> None:
    """Alias for kickoff — called by `crewai run` via pyproject.toml."""
    kickoff()


if __name__ == "__main__":
    kickoff()
