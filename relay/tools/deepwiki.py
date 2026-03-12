"""DeepWiki MCP tool — connects agents to live GitHub repo documentation.

DeepWiki is a public MCP server by Cognition that provides AI-generated
wiki documentation for any public GitHub repository.

Endpoint: https://mcp.deepwiki.com/mcp  (Streamable HTTP, no auth required)

Exposes three tools:
  - ask_question(repo_name, question)        natural language doc query
  - read_wiki_structure(repo_name)           documentation hierarchy
  - read_wiki_contents(repo_name, page_name) full wiki page content

repo_name format: "owner/repo"  e.g. "crewAIInc/crewAI"

Teaching note:
  MCPServerAdapter is used here with HTTP transport (remote server).
  The same adapter class is used in DevCrew for the local shell MCP server
  (stdio subprocess transport). The API is identical — that is the MCP
  abstraction at work.

Usage:
    with deepwiki_adapter() as tools:
        # tools is a list of BaseTool instances ready for CrewAI agents
        agent = Agent(tools=tools, ...)
"""

from __future__ import annotations

from contextlib import contextmanager

from crewai_tools import MCPServerAdapter

DEEPWIKI_URL = "https://mcp.deepwiki.com/mcp"


@contextmanager
def deepwiki_adapter():
    """Open a connection to the public DeepWiki MCP server.

    Yields:
        list[BaseTool] — the three DeepWiki tools for use with CrewAI agents.

    Note:
        Tool list is fetched at connection time. If the endpoint is
        unreachable this raises immediately — not silently during execution.
    """
    with MCPServerAdapter({"url": DEEPWIKI_URL, "transport": "streamable-http"}) as tools:
        yield list(tools)
