"""CopilotAPIClient — thin client for the Windows Copilot OpenAI-compatible API.

Consumes ``POST /v1/chat/completions`` (streaming SSE) and ``GET /v1/models``.
Designed so the coding agent can talk to its *own* API exactly like an external
OpenAI-compatible client would.

Stream events yielded by :meth:`stream_chat` are dicts with a ``type`` key:

    {"type": "content", "delta": "..."}           # assistant text delta
    {"type": "tool_call", "index": int, "id": str, "name": str, "arguments": str}
    {"type": "finish", "finish_reason": str, "conversation_id": str | None}
    {"type": "error", "message": str}
"""

from __future__ import annotations

import json
import uuid
from typing import Any

import httpx

from .config import AgentConfig


class CopilotAPIError(RuntimeError):
    """Raised when the Copilot API returns an error or is unreachable."""


class CopilotAPIClient:
    """Client for the Windows Copilot API (OpenAI-compatible)."""

    def __init__(self, config: AgentConfig | None = None, client: httpx.Client | None = None):
        self.config = config or AgentConfig()
        self._client = client or httpx.Client(timeout=self.config.timeout_seconds)

    # ------------------------------------------------------------------ HTTP

    def list_models(self) -> list[dict[str, Any]]:
        """Return the list of models advertised by the API."""
        url = f"{self.config.base_url}{self.config.models_endpoint}"
        try:
            resp = self._client.get(url, timeout=self.config.timeout_seconds)
        except httpx.RequestError as exc:
            raise CopilotAPIError(f"Failed to reach API at {url}: {exc}") from exc
        if resp.status_code >= 400:
            raise CopilotAPIError(f"GET {url} returned {resp.status_code}: {resp.text}")
        data = resp.json()
        return data.get("data", [])

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str | None = None,
        conversation_id: str | None = None,
        stream: bool = False,
    ) -> dict[str, Any]:
        """Single (non-streaming) chat completion. Returns the parsed JSON body."""
        payload = self._build_payload(messages, tools, tool_choice, conversation_id, stream)
        url = f"{self.config.base_url}{self.config.chat_endpoint}"
        try:
            resp = self._client.post(url, json=payload, timeout=self.config.timeout_seconds)
        except httpx.RequestError as exc:
            raise CopilotAPIError(f"Failed to reach API at {url}: {exc}") from exc
        if resp.status_code >= 400:
            raise CopilotAPIError(f"POST {url} returned {resp.status_code}: {resp.text}")
        return resp.json()

    def stream_chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str | None = None,
        conversation_id: str | None = None,
    ):
        """Yield :class:`dict` stream events (see module docstring)."""
        payload = self._build_payload(messages, tools, tool_choice, conversation_id, stream=True)
        url = f"{self.config.base_url}{self.config.chat_endpoint}"

        try:
            with self._client.stream(
                "POST",
                url,
                json=payload,
                headers={"Accept": "text/event-stream"},
                timeout=self.config.stream_timeout_seconds,
            ) as resp:
                if resp.status_code >= 400:
                    body = resp.read().decode("utf-8", errors="replace")
                    raise CopilotAPIError(f"POST {url} returned {resp.status_code}: {body}")
                yield from self._parse_sse(resp.iter_lines())
        except httpx.RequestError as exc:
            raise CopilotAPIError(f"Failed to stream from {url}: {exc}") from exc

    # ---------------------------------------------------------------- payload

    def _build_payload(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None,
        tool_choice: str | None,
        conversation_id: str | None,
        stream: bool,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "messages": messages,
            "stream": stream,
            "model": self.config.model,
        }
        if tools:
            payload["tools"] = tools
        if tool_choice is not None:
            payload["tool_choice"] = tool_choice
        if conversation_id is not None:
            payload["conversation_id"] = conversation_id
        # temperature / max_tokens are accepted & ignored by the server; omit.
        return payload

    # ---------------------------------------------------------------- SSE

    @staticmethod
    def _parse_sse(lines) -> Any:
        """Parse SSE lines into event dicts.

        Handles:
          - ``data: {...}`` JSON events (chat.completion.chunk objects)
          - ``data: [DONE]`` terminator
        """
        pending_tool_calls: dict[int, dict[str, Any]] = {}
        finish_reason: str | None = None
        conversation_id: str | None = None

        for raw in lines:
            if not raw or not raw.startswith("data: "):
                continue
            data_str = raw[6:].strip()
            if data_str == "[DONE]":
                break
            try:
                chunk = json.loads(data_str)
            except json.JSONDecodeError:
                continue

            if isinstance(chunk, dict):
                if "conversation_id" in chunk and chunk["conversation_id"] is not None:
                    conversation_id = chunk["conversation_id"]

                choices = chunk.get("choices") or []
                if not choices:
                    continue
                delta = choices[0].get("delta") or {}

                # Text content
                content = delta.get("content")
                if content:
                    yield {"type": "content", "delta": content}

                # Tool calls (accumulated per index across chunks)
                tc_list = delta.get("tool_calls")
                if tc_list:
                    for tc in tc_list:
                        idx = tc.get("index", 0)
                        call = pending_tool_calls.setdefault(
                            idx, {"index": idx, "id": "", "name": "", "arguments": ""}
                        )
                        if tc.get("id"):
                            call["id"] = tc["id"]
                        if tc.get("function", {}).get("name"):
                            call["name"] = tc["function"]["name"]
                        if tc.get("function", {}).get("arguments"):
                            call["arguments"] += tc["function"]["arguments"]
                        yield {"type": "tool_call", **call}

                finish = choices[0].get("finish_reason")
                if finish:
                    finish_reason = finish

        yield {
            "type": "finish",
            "finish_reason": finish_reason or "stop",
            "conversation_id": conversation_id,
        }

    def close(self) -> None:
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
