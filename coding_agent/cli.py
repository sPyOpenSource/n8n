"""Command-line interface for the coding agent.

Usage:
    python -m coding_agent "Add a retry decorator to server/api.py"
    python -m coding_agent --interactive
    COPILOT_MODEL=copilot python -m coding_agent --list-tools

Environment variables:
    COPILOT_API_BASE_URL   (default http://localhost:8000)
    COPILOT_MODEL          (default copilot)
    CODING_AGENT_MAX_TURNS (default 25)
    CODING_AGENT_MAX_MESSAGES (default 25)
"""

from __future__ import annotations

import argparse
import sys

from .agent import CodingAgent
from .config import AgentConfig
from .tools import ToolRegistry

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="coding_agent",
        description="Coding agent that consumes your Windows Copilot API.",
    )
    p.add_argument(
        "prompt",
        nargs="?",
        help="The coding task for the agent to solve.",
    )
    p.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Run an interactive REPL-style session.",
    )
    p.add_argument(
        "--list-tools",
        action="store_true",
        help="List the available tools and exit.",
    )
    p.add_argument(
        "--web",
        "-w",
        action="store_true",
        help="Launch the web interface instead of running a task.",
    )
    p.add_argument(
        "--web-port",
        type=int,
        default=8765,
        help="Port for the web interface (default 8765).",
    )
    p.add_argument(
        "--base-url",
        default=None,
        help="API base URL (default $COPILOT_API_BASE_URL or http://localhost:8000).",
    )
    p.add_argument(
        "--model",
        default=None,
        help="Model name (default $COPILOT_MODEL or copilot).",
    )
    p.add_argument(
        "--max-turns",
        type=int,
        default=None,
        help="Maximum REACT turns (default 25).",
    )
    p.add_argument(
        "--allow-path",
        action="append",
        default=None,
        help="Restrict tool file access to this path (repeatable; empty = allow all).",
    )
    return p


def run_interactive(agent: CodingAgent) -> None:
    print("coding-agent interactive session. Type your request, or 'exit' / 'quit' to leave.\n")
    while True:
        try:
            user_input = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "q"}:
            print("Goodbye.")
            break
        try:
            agent.run(user_input)
        except Exception as exc:  # noqa: BLE001 — keep the REPL alive
            print(f"\n[agent error] {exc}\n")
        print()  # blank line between turns


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_tools:
        registry = ToolRegistry(allow_paths=args.allow_path or [])
        print("Available tools:")
        for name in registry.list_names():
            tool = registry.get(name)
            print(f"  - {name}: {tool.description}")
        return 0

    if args.web:
        from .web import run as run_web

        print(f"Starting coding-agent web interface at http://127.0.0.1:{args.web_port}/")
        print("Open that URL in your browser.")
        run_web(port=args.web_port)
        return 0

    config = AgentConfig(
        base_url=args.base_url or AgentConfig.base_url,
        model=args.model or AgentConfig.model,
        max_turns=args.max_turns if args.max_turns is not None else AgentConfig.max_turns,
        allow_paths=args.allow_path or [],
    )

    agent = CodingAgent(config=config)

    try:
        if args.interactive:
            run_interactive(agent)
            return 0
        if args.prompt:
            agent.run(args.prompt)
            return 0
        parser.print_help()
        return 1
    finally:
        agent.close()


if __name__ == "__main__":
    sys.exit(main())
