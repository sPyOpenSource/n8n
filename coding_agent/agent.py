"""CodingAgent — a REACT-style coding agent that consumes your own API.

The agent loops:
  1. Call the API (streaming, with tools) using system prompt + history.
  2. Stream assistant text to the user; collect any tool calls.
  3. If tool calls were requested, execute each one and append `tool` result messages.
  4. Repeat until the model returns final text (no tool calls) or max_turns is reached.

The Windows Copilot API conversation_id is tracked across turns so multi-turn
sessions continue the same thread.

:meth:`stream_events` yields event dicts so both the CLI and a web UI can
consume the same REACT stream. :meth:`run` consumes those events and prints to
stdout (preserving the original CLI behaviour).
"""

from __future__ import annotations

from typing import Any, Generator

from .api_client import CopilotAPIClient
from .config import AgentConfig
from .prompts import SYSTEM_PROMPT, build_messages
from .tools import ToolRegistry, ToolResult


class CodingAgent:
    def __init__(
        self,
        client: CopilotAPIClient | None = None,
        registry: ToolRegistry | None = None,
        config: AgentConfig | None = None,
        system_prompt: str | None = None,
    ):
        self.config = config or AgentConfig()
        self.client = client or CopilotAPIClient(self.config)
        self.registry = registry or ToolRegistry(allow_paths=self.config.allow_paths)
        self.system_prompt = system_prompt or SYSTEM_PROMPT

        # Conversation state
        self.conversation_id = self.config.conversation_id
        self._history: list[dict[str, Any]] = []  # messages excluding system prompt
        self._prev_tool_calls: list[dict[str, Any]] | None = None

    # ------------------------------------------------------------------ public

    def stream_events(self, user_input: str) -> Generator[dict[str, Any], None, None]:
        """Run one REACT loop for ``user_input`` and yield event dicts.

        Event types:
            {"type": "turn", "turn": int}
            {"type": "delta", "delta": str}              # assistant text chunk
            {"type": "tool_call", "index": int, "id": str, "name": str, "arguments": str}
            {"type": "tool_result", "name": str, "ok": bool, "output": str}
            {"type": "finish", "text": str, "conversation_id": str | None}
            {"type": "error", "message": str}
            {"type": "done", "text": str}                  # final reply
        """
        # Seed the conversation with the user's request.
        self._history.append({"role": "user", "content": user_input})

        final_text = ""
        for turn in range(1, self.config.max_turns + 1):
            yield {"type": "turn", "turn": turn}

            messages = build_messages(self.system_prompt, self._history)

            # Collect the assistant's message for this turn.
            assistant_content = ""
            assistant_tool_calls: list[dict[str, Any]] = []  # {id, name, arguments}

            for event in self.client.stream_chat(
                messages,
                tools=self.registry.to_openai(),
                tool_choice=self.config.tool_choice,
                conversation_id=self.conversation_id,
            ):
                etype = event["type"]

                if etype == "content":
                    delta = event["delta"]
                    assistant_content += delta
                    yield {"type": "delta", "delta": delta}

                elif etype == "tool_call":
                    # Merge into existing call by index (id/name arrive on first chunk).
                    existing = next(
                        (c for c in assistant_tool_calls if c["index"] == event["index"]),
                        None,
                    )
                    if existing is None:
                        assistant_tool_calls.append(
                            {
                                "index": event["index"],
                                "id": event.get("id", ""),
                                "name": event.get("name", ""),
                                "arguments": event.get("arguments", ""),
                            }
                        )
                    else:
                        existing["arguments"] += event.get("arguments", "")

                elif etype == "finish":
                    if event.get("conversation_id"):
                        self.conversation_id = event["conversation_id"]
                    break

                elif etype == "error":
                    err = event["message"]
                    self._history.append(
                        {"role": "assistant", "content": f"[API error: {err}]"}
                    )
                    yield {"type": "error", "message": err}
                    yield {"type": "done", "text": assistant_content or final_text}
                    return

            # Persist the assistant message (with tool_calls if any).
            assistant_msg: dict[str, Any] = {"role": "assistant"}
            if assistant_content:
                assistant_msg["content"] = assistant_content
            final_text = assistant_content  # last non-tool response
            if assistant_tool_calls:
                assistant_msg["tool_calls"] = [
                    {
                        "id": c["id"] or f"call_{i}",
                        "type": "function",
                        "function": {"name": c["name"], "arguments": c["arguments"]},
                    }
                    for i, c in enumerate(assistant_tool_calls)
                ]
            self._history.append(assistant_msg)

            # If no tool calls, the model is done.
            if not assistant_tool_calls:
                yield {"type": "done", "text": final_text}
                return

            # Guard against spinning on the same tool call turn after turn.
            signature = [(c["name"], c["arguments"]) for c in assistant_tool_calls]
            if signature == self._prev_tool_calls:
                yield {
                    "type": "finish",
                    "text": final_text,
                    "conversation_id": self.conversation_id,
                    "note": "stopped: same tool call repeated consecutively",
                }
                yield {"type": "done", "text": final_text}
                return
            self._prev_tool_calls = signature

            # Otherwise execute each tool and feed results back.
            for i, call in enumerate(assistant_tool_calls):
                name = call["name"]
                try:
                    args = self._parse_arguments(call["arguments"])
                except Exception as exc:
                    args = {}
                    parse_err = str(exc)
                else:
                    parse_err = None

                if parse_err:
                    result = ToolResult(ok=False, error=f"Failed to parse tool arguments: {parse_err}")
                else:
                    result = self.registry.execute(name, args)

                self._history.append(
                    {
                        "role": "tool",
                        "tool_call_id": call["id"] or f"call_{i}",
                        "name": name,
                        "content": str(result),
                    }
                )
                yield {
                    "type": "tool_result",
                    "name": name,
                    "ok": result.ok,
                    "output": result.output,
                }

        yield {
            "type": "finish",
            "text": final_text,
            "conversation_id": self.conversation_id,
            "note": f"stopped: reached max_turns ({self.config.max_turns})",
        }
        yield {"type": "done", "text": final_text}

    def run(self, user_input: str) -> str:
        """Process a single user request through the REACT loop.

        Returns the assistant's final reply text. Prints streaming output and
        tool results to stdout as they happen.
        """
        for event in self.stream_events(user_input):
            etype = event["type"]
            if etype == "turn":
                print(f"\n[agent turn {event['turn']}]", flush=True)
            elif etype == "delta":
                print(event["delta"], end="", flush=True)
            elif etype == "tool_result":
                print(
                    f"\n[tool {event['name']}] "
                    f"{'ok' if event['ok'] else 'error'}: {event['output'][:500]}",
                    flush=True,
                )
            elif etype == "error":
                print(f"\n[error] {event['message']}", flush=True)
            elif etype == "finish":
                note = event.get("note")
                if note:
                    print(f"\n[agent] {note}", flush=True)
        print()  # newline after streaming
        return event.get("text", "") if event else ""

    def continue_(self, user_input: str) -> str:
        """Alias for run() — continues the existing conversation thread."""
        return self.run(user_input)

    # ------------------------------------------------------------------ internal

    @staticmethod
    def _parse_arguments(arguments: str) -> dict[str, Any]:
        import json

        if not arguments or not arguments.strip():
            return {}
        return json.loads(arguments)

    def close(self) -> None:
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
