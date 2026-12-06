# coding_agent

A coding agent built from the ground up that consumes **your own Windows Copilot API**
(OpenAI-compatible, `http://localhost:8000/v1`).

It runs a REACT loop: calls the API with a system prompt + tools, executes any tool
calls the model requests locally, feeds the results back, and streams the reply —
until the task is done or `max_turns` is reached.

## Install

The agent lives inside this repo and reuses its dependencies (`httpx`, `pydantic`):

```bash
# from the repo root
venv/bin/python -m coding_agent "Read server/api.py and summarize the /v1/chat/completions endpoint."
```

Make sure the API server is running first:

```bash
venv/bin/python app.py   # http://localhost:8000
```

## Usage

```bash
# One-shot task
COPILOT_API_BASE_URL=http://localhost:8000 venv/bin/python -m coding_agent \
  "Add a retry decorator to copilot/client.py"

# Interactive REPL
COPILOT_API_BASE_URL=http://localhost:8000 venv/bin/python -m coding_agent --interactive

# List available tools
venv/bin/python -m coding_agent --list-tools

# Restrict file access to specific directories
venv/bin/python -m coding_agent --allow-path /Users/xuyi/Source/Python/Windows-Copilot-API \
  "Read README.md"
```

Environment variables:
- `COPILOT_API_BASE_URL` (default `http://localhost:8000`)
- `COPILOT_MODEL` (default `copilot`)
- `CODING_AGENT_MAX_TURNS` (default `25`)
- `CODING_AGENT_MAX_MESSAGES` (default `25`)

## Programmatic API

```python
from coding_agent import CodingAgent

agent = CodingAgent()
reply = agent.run("Write a unit test for server/router.py")
print(reply)
```

## Built-in tools

`read_file`, `write_file`, `edit_file` (str_replace), `run_shell`, `glob_files`,
`grep_files`. File access can be restricted with `--allow-path` (repeatable; empty =
allow everywhere).

## How it consumes your API

- `POST /v1/chat/completions` (streaming SSE, OpenAI-compatible) with `tools` /
  `tool_choice` and the Copilot-specific `conversation_id` field for thread continuity.
- `GET /v1/models` for model discovery.
- Assistant `tool_calls` are accumulated across SSE chunks, executed locally, and
  returned as `tool` result messages in the next API turn.

## Files

```
coding_agent/
  __init__.py    public API + version
  __main__.py    python -m coding_agent entry point (CLI)
  cli.py         CLI (argparse)
  config.py      AgentConfig (env-based)
  api_client.py  CopilotAPIClient — HTTP + SSE consumer
  tools.py       Tool + ToolRegistry + built-in tools
  prompts.py     SYSTEM_PROMPT + build_messages
  agent.py       CodingAgent — REACT loop (stream_events + run)
  web.py         FastAPI app + HTML/JS frontend
```

## Web interface

Launch a browser-based chat UI for the agent:

```bash
# Standalone (port 8765)
python -m coding_agent.web
# or via the CLI
python -m coding_agent --web
# custom port
python -m coding_agent --web --web-port 9000
```

Open `http://127.0.0.1:8765/` in your browser. It lets you:
- Create / switch between agent sessions (each keeps its own conversation thread)
- Send messages and watch the assistant stream its reply
- See tool calls and results (read_file, write_file, edit_file, run_shell, glob_files, grep_files)
- Delete sessions when done

### Mount into your existing Copilot API server

The agent web app is a plain FastAPI app, so you can mount it alongside your
existing server (`server/api.py`) under a path prefix:

```python
# server/api.py  (add after `app = FastAPI(...)`)
from coding_agent.web import create_agent_app

app.mount("/agent", create_agent_app())
```

Then the coding-agent UI is available at `http://localhost:8000/agent/` and its
API at `http://localhost:8000/agent/agents`, `/agent/agents/{id}/chat`, etc.

## How it consumes your API
