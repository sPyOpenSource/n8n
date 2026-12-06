"""coding_agent — a coding agent built from the ground up that consumes the
Windows Copilot API (OpenAI-compatible) at http://localhost:8000/v1.

The agent runs a REACT loop: it calls the API with a system prompt and a set of
tools, executes any tool calls the model requests, feeds the results back, and
streams the assistant's reply to the user — until the task is done.

Example:
    from coding_agent import CodingAgent

    agent = CodingAgent()
    agent.run("Add a retry decorator to server/api.py")
"""

from .agent import CodingAgent
from .api_client import CopilotAPIClient
from .config import AgentConfig
from .tools import (  # noqa: F401
    Tool,
    ToolRegistry,
    ToolResult,
    _read_file as read_file,
    _write_file as write_file,
    _edit_file as edit_file,
    _run_shell as run_shell,
    _glob_files as glob_files,
    _grep_files as grep_files,
)

__all__ = [
    "CodingAgent",
    "CopilotAPIClient",
    "AgentConfig",
    "Tool",
    "ToolRegistry",
    "ToolResult",
    "read_file",
    "write_file",
    "edit_file",
    "run_shell",
    "glob_files",
    "grep_files",
]


def create_agent_app():
    """Lazy import so FastAPI/uvicorn aren't required to import the package."""
    from .web import create_agent_app as _app

    return _app()


def run_web(**kwargs):
    """Lazy import so FastAPI/uvicorn aren't required to import the package."""
    from .web import run as _run

    return _run(**kwargs)

__version__ = "0.1.0"
