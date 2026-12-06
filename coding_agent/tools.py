"""Tool system for the coding agent.

Defines a :class:`Tool` base class, a :class:`ToolResult`, a registry of
built-in tools (read / write / edit / shell / glob / grep), and a helper to
convert tools into OpenAI-compatible tool definitions.
"""

from __future__ import annotations

import fnmatch
import os
import shlex
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable


@dataclass
class ToolResult:
    """Outcome of executing a single tool."""

    ok: bool
    output: str = ""
    error: str = ""

    def __str__(self) -> str:
        if self.ok:
            return self.output
        return f"[error] {self.error}"


class Tool:
    """A callable tool the model can request via tool calling."""

    def __init__(
        self,
        name: str,
        description: str,
        parameters: dict[str, Any],
        func: Callable[..., ToolResult],
    ):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.func = func

    def to_openai(self) -> dict[str, Any]:
        """OpenAI ``tools`` array entry for this tool."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }

    def execute(self, **kwargs) -> ToolResult:
        try:
            return self.func(**kwargs)
        except TypeError as exc:
            return ToolResult(ok=False, error=f"Invalid arguments for {self.name}: {exc}")
        except Exception as exc:  # noqa: BLE001 — surface any tool failure to the model
            return ToolResult(ok=False, error=f"{self.name} failed: {exc}")


# --------------------------------------------------------------------------- path safety

def _is_within(path: str | Path, roots: list[str]) -> bool:
    """True if ``path`` is inside one of ``roots`` (or roots is empty = allow all)."""
    if not roots:
        return True
    resolved = Path(path).resolve()
    for root in roots:
        root_resolved = Path(root).resolve()
        try:
            resolved.relative_to(root_resolved)
            return True
        except ValueError:
            continue
    return False


# --------------------------------------------------------------------------- built-in tools

def _read_file(path: str, allow_paths: list[str] | None = None) -> ToolResult:
    if not _is_within(path, allow_paths or []):
        return ToolResult(ok=False, error=f"Access denied: {path} is outside allowed paths")
    p = Path(path)
    if not p.exists():
        return ToolResult(ok=False, error=f"File not found: {path}")
    if p.is_dir():
        return ToolResult(ok=False, error=f"Is a directory: {path}")
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ToolResult(ok=False, error=f"File is not valid UTF-8: {path}")
    except OSError as exc:
        return ToolResult(ok=False, error=f"Could not read {path}: {exc}")
    return ToolResult(ok=True, output=text)


def _write_file(path: str, content: str, allow_paths: list[str] | None = None) -> ToolResult:
    if not _is_within(path, allow_paths or []):
        return ToolResult(ok=False, error=f"Access denied: {path} is outside allowed paths")
    p = Path(path)
    try:
        if p.parent and not p.parent.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    except OSError as exc:
        return ToolResult(ok=False, error=f"Could not write {path}: {exc}")
    return ToolResult(ok=True, output=f"Wrote {len(content)} characters to {path}")


def _edit_file(path: str, old_str: str, new_str: str, allow_paths: list[str] | None = None) -> ToolResult:
    """str_replace: replace exactly one occurrence of old_str with new_str."""
    if not _is_within(path, allow_paths or []):
        return ToolResult(ok=False, error=f"Access denied: {path} is outside allowed paths")
    p = Path(path)
    if not p.exists():
        return ToolResult(ok=False, error=f"File not found: {path}")
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        return ToolResult(ok=False, error=f"Could not read {path}: {exc}")
    count = text.count(old_str)
    if count == 0:
        return ToolResult(ok=False, error=f"old_str not found in {path}")
    if count > 1:
        return ToolResult(ok=False, error=f"old_str found {count} times in {path}; make it more specific")
    new_text = text.replace(old_str, new_str, 1)
    try:
        p.write_text(new_text, encoding="utf-8")
    except OSError as exc:
        return ToolResult(ok=False, error=f"Could not write {path}: {exc}")
    return ToolResult(ok=True, output=f"Edited {path} (1 replacement)")


def _run_shell(command: str, timeout: float = 60.0) -> ToolResult:
    try:
        proc = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return ToolResult(ok=False, error=f"Command timed out after {timeout}s: {command}")
    except OSError as exc:
        return ToolResult(ok=False, error=f"Could not run command: {exc}")

    parts = []
    if proc.stdout:
        parts.append(f"$ stdout:\n{proc.stdout}")
    if proc.stderr:
        parts.append(f"$ stderr:\n{proc.stderr}")
    parts.append(f"$ exit code: {proc.returncode}")
    output = "\n".join(parts)
    return ToolResult(ok=proc.returncode == 0, output=output)


def _glob_files(pattern: str, root: str = ".", allow_paths: list[str] | None = None) -> ToolResult:
    if not _is_within(root, allow_paths or []):
        return ToolResult(ok=False, error=f"Access denied: {root} is outside allowed paths")
    try:
        matches = [str(p) for p in Path(root).rglob(pattern)]
    except OSError as exc:
        return ToolResult(ok=False, error=f"Glob failed: {exc}")
    matches.sort()
    if not matches:
        return ToolResult(ok=True, output=f"No files matched {pattern!r} under {root}")
    return ToolResult(ok=True, output="\n".join(matches))


def _grep_files(pattern: str, root: str = ".", allow_paths: list[str] | None = None) -> ToolResult:
    if not _is_within(root, allow_paths or []):
        return ToolResult(ok=False, error=f"Access denied: {root} is outside allowed paths")
    try:
        import subprocess as _sp
        proc = _sp.run(
            ["grep", "-rn", "--exclude-dir=.git", "--exclude-dir=__pycache__", pattern, root],
            capture_output=True, text=True, timeout=30,
        )
    except OSError as exc:
        return ToolResult(ok=False, error=f"Grep failed: {exc}")
    if proc.returncode not in (0, 1):
        return ToolResult(ok=False, error=f"Grep error (exit {proc.returncode}): {proc.stderr}")
    if proc.returncode == 1:
        return ToolResult(ok=True, output=f"No matches for {pattern!r} under {root}")
    return ToolResult(ok=True, output=proc.stdout)


# --------------------------------------------------------------------------- registry

def _default_tools(allow_paths: list[str] | None = None) -> dict[str, Tool]:
    ap = allow_paths or []
    return {
        "read_file": Tool(
            name="read_file",
            description="Read the full contents of a file. Returns the file text.",
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file to read"},
                },
                "required": ["path"],
                "additionalProperties": False,
            },
            func=lambda **kw: _read_file(kw["path"], ap),
        ),
        "write_file": Tool(
            name="write_file",
            description="Create or overwrite a file with the given text content. Creates parent directories as needed.",
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path of the file to write"},
                    "content": {"type": "string", "description": "Text content to write to the file"},
                },
                "required": ["path", "content"],
                "additionalProperties": False,
            },
            func=lambda **kw: _write_file(kw["path"], kw["content"], ap),
        ),
        "edit_file": Tool(
            name="edit_file",
            description="Replace exactly one occurrence of old_str with new_str in a file. old_str must appear exactly once.",
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path of the file to edit"},
                    "old_str": {"type": "string", "description": "Exact text to find and replace"},
                    "new_str": {"type": "string", "description": "Text to replace old_str with"},
                },
                "required": ["path", "old_str", "new_str"],
                "additionalProperties": False,
            },
            func=lambda **kw: _edit_file(kw["path"], kw["old_str"], kw["new_str"], ap),
        ),
        "run_shell": Tool(
            name="run_shell",
            description="Run a shell command and return stdout, stderr, and exit code. Use with care.",
            parameters={
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to execute"},
                    "timeout": {"type": "number", "description": "Timeout in seconds (default 60)"},
                },
                "required": ["command"],
                "additionalProperties": False,
            },
            func=lambda **kw: _run_shell(kw["command"], kw.get("timeout", 60.0)),
        ),
        "glob_files": Tool(
            name="glob_files",
            description="Find files matching a glob pattern under a root directory.",
            parameters={
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob pattern, e.g. '**/*.py'"},
                    "root": {"type": "string", "description": "Root directory to search (default '.')"},
                },
                "required": ["pattern"],
                "additionalProperties": False,
            },
            func=lambda **kw: _glob_files(kw["pattern"], kw.get("root", "."), ap),
        ),
        "grep_files": Tool(
            name="grep_files",
            description="Search for a regex pattern in files under a root directory (uses grep -rn).",
            parameters={
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Regex pattern to search for"},
                    "root": {"type": "string", "description": "Root directory to search (default '.')"},
                },
                "required": ["pattern"],
                "additionalProperties": False,
            },
            func=lambda **kw: _grep_files(kw["pattern"], kw.get("root", "."), ap),
        ),
    }


class ToolRegistry:
    """Holds tools and exposes them to the agent loop."""

    def __init__(self, tools: dict[str, Tool] | None = None, allow_paths: list[str] | None = None):
        self._tools = dict(tools) if tools else _default_tools(allow_paths)

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def list_names(self) -> list[str]:
        return sorted(self._tools)

    def to_openai(self) -> list[dict[str, Any]]:
        return [t.to_openai() for t in self._tools.values()]

    def execute(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        tool = self.get(name)
        if tool is None:
            return ToolResult(ok=False, error=f"Unknown tool: {name}")
        return tool.execute(**arguments)
