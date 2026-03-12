"""GitHub MCP server — wraps the GitHub API via the `pygithub` library.

Exposes tools for creating branches, committing files, opening PRs,
and merging PRs.

Usage:
    python -m relay.mcp_servers.github_server
"""

from __future__ import annotations

import json
import os

from fastmcp import FastMCP

mcp = FastMCP("github")

_GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
_GITHUB_REPO: str = os.getenv("GITHUB_REPO", "")


def _get_repo():
    """Lazy-init the GitHub repo object."""
    from github import Github

    gh = Github(_GITHUB_TOKEN)
    return gh.get_repo(_GITHUB_REPO)


@mcp.tool
def create_branch(branch_name: str, base: str = "main") -> str:
    """Create a new branch from a base branch.

    Args:
        branch_name: Name for the new branch.
        base: Base branch to branch from. Defaults to 'main'.

    Returns:
        JSON with branch name and ref, or error.
    """
    try:
        repo = _get_repo()
        source = repo.get_branch(base)
        ref = repo.create_git_ref(
            ref=f"refs/heads/{branch_name}",
            sha=source.commit.sha,
        )
        return json.dumps(
            {"status": "ok", "branch": branch_name, "sha": ref.object.sha}
        )
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool
def commit_files(
    branch: str,
    message: str,
    files: str,
) -> str:
    """Commit file changes to a branch.

    Args:
        branch: Target branch name.
        message: Commit message.
        files: JSON string mapping file paths to their content.
               Example: '{"src/main.py": "print(1)", "tests/test.py": "..."}'

    Returns:
        JSON with commit SHA or error.
    """
    try:
        repo = _get_repo()
        file_map: dict[str, str] = json.loads(files)

        for file_path, content in file_map.items():
            try:
                existing = repo.get_contents(file_path, ref=branch)
                repo.update_file(
                    file_path,
                    message,
                    content,
                    existing.sha,
                    branch=branch,
                )
            except Exception:
                repo.create_file(
                    file_path,
                    message,
                    content,
                    branch=branch,
                )

        branch_ref = repo.get_branch(branch)
        return json.dumps(
            {"status": "ok", "branch": branch, "sha": branch_ref.commit.sha}
        )
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool
def create_pr(branch: str, title: str, body: str = "") -> str:
    """Open a pull request.

    Args:
        branch: Source branch with changes.
        title: PR title.
        body: PR description/body. Defaults to empty.

    Returns:
        JSON with PR number, URL, or error.
    """
    try:
        repo = _get_repo()
        pr = repo.create_pull(
            title=title,
            body=body or f"Automated PR from Relay for branch `{branch}`.",
            head=branch,
            base="main",
        )
        return json.dumps(
            {
                "status": "ok",
                "number": pr.number,
                "url": pr.html_url,
            }
        )
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool
def merge_pr(pr_number: int) -> str:
    """Merge a pull request.

    Args:
        pr_number: The PR number to merge.

    Returns:
        JSON confirmation or error.
    """
    try:
        repo = _get_repo()
        pr = repo.get_pull(pr_number)
        result = pr.merge(merge_method="squash")
        return json.dumps(
            {
                "status": "ok",
                "merged": result.merged,
                "sha": result.sha,
            }
        )
    except Exception as e:
        return json.dumps({"error": str(e)})


if __name__ == "__main__":
    mcp.run()
