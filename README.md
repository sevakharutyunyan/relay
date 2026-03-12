# Relay

AI Dev Relay — reads a task from Notion, plans it, writes and tests the code, reviews it, and opens a GitHub PR. Fully automated.

## Setup

### 1. Install

```bash
uv sync
cp .env.example .env
# edit .env with your credentials
```

### 2. Notion

1. Go to [notion.so/my-integrations](https://notion.so/my-integrations) → **New integration** → copy the **Internal Integration Secret**
2. Open your task database in Notion → copy the 32-char ID from the URL (the part after the last `/` before `?`)
3. In the database: `...` → **Connections** → add your integration

```env
NOTION_API_TOKEN=secret_...
NOTION_DATABASE_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

Optional:
```env
RELAY_NOTION_READY_STATUS=Ready for AI   # status value that triggers the pipeline (default: Ready for AI)
RELAY_NOTION_STATUS_PROPERTY=Status      # name of the status property (default: Status)
```

Tasks must have: **Title** (title property), **Description** (rich text), **Status** (status).

### 3. GitHub

1. Go to [github.com/settings/tokens](https://github.com/settings/tokens) → **Fine-grained tokens** → New token
2. Grant **Contents** (read/write) and **Pull requests** (read/write) on the target repo

```env
GITHUB_TOKEN=ghp_...
GITHUB_REPO=owner/repo
```

### 4. OpenAI

```env
OPENAI_API_KEY=sk-...
RELAY_MODEL=openai/gpt-4o   # optional, default: openai/gpt-4o
```

---

## Run

```bash
# List Notion tasks
relay list
relay list --status "Ready for AI"

# Run the full pipeline for a task (Notion page UUID)
relay run <notion-page-id>
```

Or via the crewai CLI (enabled by `[tool.crewai] type = "flow"` in `pyproject.toml`):

```bash
RELAY_TASK_ID=<notion-page-id> crewai run
```

---

## Run a crew standalone

Each crew has a `main.py` with a `run()` function for isolated testing without the full flow.

```bash
# ArchitectCrew — takes a task description + workspace path, returns a markdown plan
uv run python -m relay.crews.architect_crew.main

# EngineerCrew — takes a plan + workspace path, writes files, runs tests
uv run python -m relay.crews.engineer_crew.main

# ReviewerCrew — takes a plan + workspace path, returns {"verdict": "approved"|"revise", "feedback": "..."}
uv run python -m relay.crews.reviewer_crew.main
```

---

## pyproject.toml

`[tool.crewai] type = "flow"` registers this as a CrewAI Flow project. It enables:

```bash
crewai run          # kicks off RelayFlow
crewai flow plot    # generates an HTML diagram of the flow graph
```
