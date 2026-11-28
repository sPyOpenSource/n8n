# WebSocket Provider Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a generic WebSocket-backed provider that routes `POST /v1/chat/completions` to an external server over one persistent, bidirectional connection with request-ID correlation.

**Architecture:** `WebSocketProvider(AbstractProvider)` uses `websocket-client` for a lazily opened socket plus a daemon reader thread. Requests get UUIDs; the reader dispatches pushed frames to per-request queues by ID. `chat()` returns one completion; `stream()` converts pushed chunk frames into the SSE chunks the existing router already expects. Registration in the router is the only server-side change.

**Tech Stack:** Python 3.10+, FastAPI, `websocket-client>=1.7`, pytest

## Global Constraints

- One persistent `ws://`/`wss://` connection per provider instance; lazily created; one daemon reader thread; all writes serialized under `self._write_lock`.
- Wire protocol: outbound `{"id": str, "type": "chat"|"stream"|"cancel", "conversation_id": str|null, "request": {...}}`; inbound `{"id": str, "type": "result"|"chunk"|"done"|"error", ...}`.
- Errors: server error frames and transport failures become `ProviderError`; rate-limit errors become `ResourceExhausted` so the router fails over.
- Config keys come from `os.environ` first with `config.get()` fallback; `WEBSOCKET_TIMEOUT` is converted to `float`; a blank `WEBSOCKET_URL` means unavailable.
- Router compatibility: `server/router.py` calls `provider.chat(messages, tools=..., tool_choice=..., conversation_id=...)` **without** `model`. Provider methods must declare `model=None` and use `model or self.default_model`.
- Tests must not need a live WebSocket server: patch `websocket.create_connection` with the `FakeWebSocket` defined in Task 1.
- The untracked file `hybrid_search.py` is unrelated user work; never stage, modify, or delete it.

---

### Task 1: WebSocket provider core and tests

**Files:**
- Create: `copilot/providers/websocket_provider.py`
- Create: `tests/test_websocket_provider.py`
- Modify: `requirements.txt` (add dependency)
- Modify: `server/config.py` (`DEFAULTS`, after `"OPENCODE_ZEN_BASE_URL"`)

**Interfaces:**
- Consumes: `AbstractProvider` (`copilot/providers/base.py`), `ProviderError` / `ResourceExhausted` (`copilot/driver.py`), `sse_event` / `stream_chunk` / `new_id` (`server/openai_format.py`), `config` (`server/config.py`).
- Produces: `WebSocketProvider()` with `is_available() -> bool`, `list_models() -> list[dict]`, `chat(messages, model=None, tools=None, tool_choice=None, conversation_id=None) -> dict`, `stream(...) -> Generator[str, None, None]`, `close() -> None`; attributes `_url`, `_api_key`, `_timeout`, `_models`, `_ws`, `_reader`, `_pending`, `_write_lock`, `_state_lock`.

- [ ] **Step 1: Add the dependency and prepare the test environment**

Append to `requirements.txt`:

```text
websocket-client>=1.7
```

Run:

```bash
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements.txt pytest
```

Expected: install completes without errors. Use Python 3.13: the base interpreter is 3.14, where the installed `curl_cffi` binary fails to import (`symbol not found in flat namespace '_CFArrayAppendValue'`), and it has no pytest. All later `pytest` commands assume this activated venv.

- [ ] **Step 2: Write the failing tests**

Create `tests/test_websocket_provider.py` with the complete contents below:

```python
"""Tests for WebSocketProvider (persistent push/pull protocol)."""

import json
import queue
import threading

import pytest
import websocket

from copilot.driver import ResourceExhausted
from copilot.providers import websocket_provider as wsp
from server.router import Router

_MESSAGES = [{"role": "user", "content": "hello"}]


class FakeWebSocket:
    """In-memory peer. A handler receives (fake, frame) and enqueues replies."""

    def __init__(self):
        self.sent = []
        self.inbound = queue.Queue()
        self.closed = False
        self.fail_recv = 0
        self.handler = None

    def send(self, payload):
        frame = json.loads(payload)
        self.sent.append(frame)
        if self.handler:
            self.handler(self, frame)

    def recv(self):
        if self.fail_recv:
            self.fail_recv -= 1
            raise RuntimeError("socket died")
        try:
            return self.inbound.get(timeout=0.05)
        except queue.Empty:
            raise websocket.WebSocketTimeoutException("idle")

    def close(self):
        self.closed = True
        self.inbound.put(None)


@pytest.fixture
def ws_env(monkeypatch):
    state = {"created": [], "handler": None, "fail_first_recv": 0}

    def factory(*args, **kwargs):
        fake = FakeWebSocket()
        fake.handler = state["handler"]
        fake.fail_recv = state["fail_first_recv"]
        state["fail_first_recv"] = 0
        state["created"].append(fake)
        return fake

    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    monkeypatch.setattr(wsp.websocket, "create_connection", factory)
    return state


@pytest.fixture
def provider(ws_env):
    p = wsp.WebSocketProvider()
    yield p
    p.close()


def result_frame(frame, content="hi"):
    return {
        "id": frame["id"],
        "type": "result",
        "data": {
            "id": "chatcmpl-ws",
            "object": "chat.completion",
            "created": 0,
            "model": "copilot",
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }],
        },
    }


def chunk_frame(frame, content):
    return {
        "id": frame["id"],
        "type": "chunk",
        "data": {
            "id": "chatcmpl-ws",
            "object": "chat.completion.chunk",
            "created": 0,
            "model": "copilot",
            "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": None}],
        },
    }


def sse_payload(text):
    return json.loads(text[6:].strip())


def test_is_available_without_url(monkeypatch):
    monkeypatch.delenv("WEBSOCKET_URL", raising=False)
    monkeypatch.setattr(wsp.config, "get", lambda key, *a: None)
    assert wsp.WebSocketProvider().is_available() is False


def test_is_available_with_url(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    assert wsp.WebSocketProvider().is_available() is True


def test_list_models_default(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    monkeypatch.delenv("WEBSOCKET_MODELS", raising=False)
    monkeypatch.setattr(wsp.config, "get", lambda key, *a: None)
    ids = [m["id"] for m in wsp.WebSocketProvider().list_models()]
    assert ids == ["copilot"]


def test_list_models_custom(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    monkeypatch.setenv("WEBSOCKET_MODELS", "a, b")
    ids = [m["id"] for m in wsp.WebSocketProvider().list_models()]
    assert ids == ["a", "b"]


def test_chat_returns_result(ws_env, provider):
    ws_env["handler"] = lambda fake, frame: fake.inbound.put(json.dumps(result_frame(frame)))
    result = provider.chat(_MESSAGES)
    assert result["choices"][0]["message"]["content"] == "hi"
    sent = ws_env["created"][0].sent
    assert sent[0]["type"] == "chat"
    assert sent[0]["request"]["messages"] == _MESSAGES
    assert sent[0]["request"]["stream"] is False
    assert len(ws_env["created"]) == 1  # connection is reused


def test_concurrent_requests_correlate_by_id(ws_env, provider):
    seen = []
    lock = threading.Lock()

    def handler(fake, frame):
        if frame["type"] != "chat":
            return
        with lock:
            seen.append(frame)
            if len(seen) == 2:
                for item in reversed(seen):
                    fake.inbound.put(json.dumps(result_frame(
                        item, item["request"]["messages"][0]["content"]
                    )))

    ws_env["handler"] = handler
    outputs = {}

    def run(n):
        outputs[n] = provider.chat(
            [{"role": "user", "content": f"msg-{n}"}]
        )["choices"][0]["message"]["content"]

    threads = [threading.Thread(target=run, args=(n,)) for n in (1, 2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=5)
    assert all(not t.is_alive() for t in threads)
    assert outputs == {1: "msg-1", 2: "msg-2"}


def test_chat_error_frame_maps_to_provider_error(ws_env, provider):
    def handler(fake, frame):
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error", "error": {"message": "boom"}
        }))

    ws_env["handler"] = handler
    with pytest.raises(wsp.ProviderError, match="boom"):
        provider.chat(_MESSAGES)


def test_rate_limit_error_maps_to_resource_exhausted(ws_env, provider):
    def handler(fake, frame):
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error",
            "error": {"message": "slow down", "code": "rate_limit_exceeded"},
        }))

    ws_env["handler"] = handler
    with pytest.raises(ResourceExhausted, match="slow down"):
        provider.chat(_MESSAGES)


def test_connection_failure_maps_to_provider_error(monkeypatch, provider):
    def refuse(*args, **kwargs):
        raise ConnectionError("refused")

    monkeypatch.setattr(wsp.websocket, "create_connection", refuse)
    with pytest.raises(wsp.ProviderError, match="refused"):
        provider.chat(_MESSAGES)


def test_invalid_url_scheme(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "http://example.test")
    monkeypatch.setattr(wsp.config, "get", lambda key, *a: None)
    p = wsp.WebSocketProvider()
    with pytest.raises(wsp.ProviderError, match="Invalid WEBSOCKET_URL scheme"):
        p.chat(_MESSAGES)


def test_chat_timeout_maps_to_provider_error(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    monkeypatch.setenv("WEBSOCKET_TIMEOUT", "0.2")
    monkeypatch.setattr(wsp.config, "get", lambda key, *a: None)
    fake = FakeWebSocket()
    monkeypatch.setattr(wsp.websocket, "create_connection", lambda *a, **k: fake)
    p = wsp.WebSocketProvider()
    try:
        with pytest.raises(wsp.ProviderError, match="timed out"):
            p.chat(_MESSAGES)
    finally:
        p.close()


def test_stream_chunks_then_done(ws_env, provider):
    def handler(fake, frame):
        if frame["type"] != "stream":
            return
        fake.inbound.put(json.dumps(chunk_frame(frame, "hel")))
        fake.inbound.put(json.dumps(chunk_frame(frame, "lo")))
        fake.inbound.put(json.dumps({"id": frame["id"], "type": "done"}))

    ws_env["handler"] = handler
    frames = list(provider.stream(_MESSAGES))
    assert len(frames) == 3
    assert sse_payload(frames[0])["choices"][0]["delta"]["content"] == "hel"
    assert sse_payload(frames[1])["choices"][0]["delta"]["content"] == "lo"
    assert frames[2] == "data: [DONE]\n\n"
    assert ws_env["created"][0].sent[0]["request"]["stream"] is True


def test_stream_error_before_chunks_raises(ws_env, provider):
    def handler(fake, frame):
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error", "error": {"message": "boom"}
        }))

    ws_env["handler"] = handler
    with pytest.raises(wsp.ProviderError, match="boom"):
        list(provider.stream(_MESSAGES))


def test_stream_error_after_chunks_emits_error_chunk(ws_env, provider):
    def handler(fake, frame):
        fake.inbound.put(json.dumps(chunk_frame(frame, "partial")))
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error", "error": {"message": "bad upstream"}
        }))

    ws_env["handler"] = handler
    frames = list(provider.stream(_MESSAGES))
    assert sse_payload(frames[0])["choices"][0]["delta"]["content"] == "partial"
    error_chunk = sse_payload(frames[1])
    assert error_chunk["choices"][0]["finish_reason"] == "error"
    assert "bad upstream" in error_chunk["choices"][0]["delta"]["content"]
    assert frames[2] == "data: [DONE]\n\n"


def test_stream_cancel_on_early_exit(ws_env, provider):
    def handler(fake, frame):
        if frame["type"] == "stream":
            fake.inbound.put(json.dumps(chunk_frame(frame, "partial")))

    ws_env["handler"] = handler
    gen = provider.stream(_MESSAGES)
    assert sse_payload(next(gen))["choices"][0]["delta"]["content"] == "partial"
    gen.close()
    sent = ws_env["created"][0].sent
    assert sent[-1]["type"] == "cancel"
    assert sent[-1]["id"] == sent[0]["id"]


def test_reconnect_after_reader_failure(ws_env, provider):
    ws_env["fail_first_recv"] = 1
    with pytest.raises(wsp.ProviderError, match="socket died"):
        provider.chat(_MESSAGES)
    ws_env["handler"] = lambda fake, frame: fake.inbound.put(json.dumps(result_frame(frame)))
    assert provider.chat(_MESSAGES)["choices"][0]["message"]["content"] == "hi"
    assert len(ws_env["created"]) == 2
```

- [ ] **Step 3: Run the tests to verify they fail**

Run: `pytest tests/test_websocket_provider.py -q`
Expected: collection error `ModuleNotFoundError: No module named 'copilot.providers.websocket_provider'`.

- [ ] **Step 4: Add config keys and implement the provider**

Insert these keys into `server/config.py`, inside `ConfigManager.DEFAULTS` immediately after `"OPENCODE_ZEN_BASE_URL"`:

```python
            "WEBSOCKET_URL": "",
            "WEBSOCKET_API_KEY": "",
            "WEBSOCKET_MODELS": "copilot",
            "WEBSOCKET_TIMEOUT": 60,
```

Create `copilot/providers/websocket_provider.py` with the complete contents below:

```python
"""WebSocket provider — persistent bidirectional push/pull protocol."""

import json
import logging
import os
import queue
import threading
import time
import uuid
from typing import Generator

import websocket

from copilot.driver import ProviderError, ResourceExhausted
from server.config import config

from .base import AbstractProvider

log = logging.getLogger(__name__)


class WebSocketProvider(AbstractProvider):
    """Provider backed by one persistent WebSocket connection.

    Requests carry UUIDs. A reader thread dispatches pushed frames to the
    queue registered for that UUID, so concurrent callers share the socket
    without mixing responses.
    """

    label = "WebSocket"
    url = ""
    working = True
    supports_stream = True
    default_model = "copilot"
    needs_auth = False

    def __init__(self):
        super().__init__()
        self._url = str(os.environ.get("WEBSOCKET_URL") or config.get("WEBSOCKET_URL") or "").strip()
        self._api_key = str(os.environ.get("WEBSOCKET_API_KEY") or config.get("WEBSOCKET_API_KEY") or "").strip()
        self._timeout = float(os.environ.get("WEBSOCKET_TIMEOUT") or config.get("WEBSOCKET_TIMEOUT") or 60)
        models = os.environ.get("WEBSOCKET_MODELS") or config.get("WEBSOCKET_MODELS") or "copilot"
        self._models = [name.strip() for name in str(models).split(",") if name.strip()]
        self._ws = None
        self._reader = None
        self._pending: dict[str, queue.Queue] = {}
        self._write_lock = threading.Lock()
        self._state_lock = threading.Lock()

    def is_available(self) -> bool:
        return bool(self._url)

    def list_models(self) -> list[dict]:
        return [
            {"id": name, "object": "model", "created": 0, "owned_by": "websocket"}
            for name in self._models
        ]

    def _connect(self):
        with self._state_lock:
            if self._ws is not None:
                return self._ws
            if not self.is_available():
                raise ProviderError("WEBSOCKET_URL is not configured")
            if not self._url.startswith(("ws://", "wss://")):
                raise ProviderError(f"Invalid WEBSOCKET_URL scheme: {self._url!r}")
            headers = [f"Authorization: Bearer {self._api_key}"] if self._api_key else None
            try:
                ws = websocket.create_connection(self._url, header=headers, timeout=self._timeout)
            except Exception as exc:
                raise ProviderError(f"WebSocket connection failed: {exc}") from exc
            self._ws = ws
            self._reader = threading.Thread(
                target=self._read_loop, args=(ws,), name="ws-provider-reader", daemon=True
            )
            self._reader.start()
            return ws

    def _read_loop(self, ws):
        reason = "WebSocket reader stopped"
        try:
            while True:
                try:
                    raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue  # idle socket: the per-request queue has its own timeout
                if raw is None or raw == "":
                    reason = "WebSocket connection closed"
                    break
                try:
                    frame = json.loads(raw)
                except (TypeError, ValueError):
                    log.warning("Ignoring malformed WebSocket frame")
                    continue
                if not isinstance(frame, dict):
                    continue
                request_id = frame.get("id")
                if not isinstance(request_id, str):
                    continue
                with self._state_lock:
                    target = self._pending.get(request_id)
                if target is not None:
                    target.put(frame)
        except Exception as exc:
            reason = f"WebSocket reader failed: {exc}"
        finally:
            self._drop_connection(ws, reason)

    def _drop_connection(self, ws, reason: str):
        with self._state_lock:
            if self._ws is ws:
                self._ws = None
                self._reader = None
            pending = list(self._pending.values())
            self._pending.clear()
        for target in pending:
            target.put({"type": "error", "error": {"message": reason, "type": "connection_error"}})
        try:
            ws.close()
        except Exception:
            pass

    def _send(self, frame: dict):
        ws = self._connect()
        try:
            with self._write_lock:
                ws.send(json.dumps(frame))
        except Exception as exc:
            self._drop_connection(ws, f"WebSocket send failed: {exc}")
            raise ProviderError(f"WebSocket send failed: {exc}") from exc

    def _start(self, frame_type: str, request: dict, conversation_id):
        request_id = uuid.uuid4().hex
        target: queue.Queue = queue.Queue()
        with self._state_lock:
            self._pending[request_id] = target
        try:
            self._send({
                "id": request_id,
                "type": frame_type,
                "conversation_id": conversation_id,
                "request": request,
            })
        except Exception:
            with self._state_lock:
                self._pending.pop(request_id, None)
            raise
        return request_id, target

    def _forget(self, request_id: str):
        with self._state_lock:
            self._pending.pop(request_id, None)

    def _cancel(self, request_id: str):
        try:
            self._send({"id": request_id, "type": "cancel"})
        except ProviderError:
            pass

    @staticmethod
    def _error(frame: dict):
        error = frame.get("error") if isinstance(frame.get("error"), dict) else {}
        message = str(error.get("message") or "WebSocket request failed")
        code = str(error.get("code") or error.get("type") or "").lower()
        if "429" in code or "rate_limit" in code:
            return ResourceExhausted(message)
        return ProviderError(message)

    def chat(
        self,
        messages,
        model=None,
        tools=None,
        tool_choice=None,
        conversation_id=None,
    ) -> dict:
        model = model or self.default_model
        request = {
            "model": model,
            "messages": messages,
            "tools": tools,
            "tool_choice": tool_choice,
            "stream": False,
        }
        request_id, target = self._start("chat", request, conversation_id)
        try:
            try:
                frame = target.get(timeout=self._timeout)
            except queue.Empty as exc:
                raise ProviderError("WebSocket chat request timed out") from exc
            if frame.get("type") == "error":
                raise self._error(frame)
            if frame.get("type") != "result" or not isinstance(frame.get("data"), dict):
                raise ProviderError("Unexpected WebSocket reply for chat request")
            return frame["data"]
        finally:
            self._forget(request_id)

    def stream(
        self,
        messages,
        model=None,
        tools=None,
        tool_choice=None,
        conversation_id=None,
    ) -> Generator[str, None, None]:
        from server.openai_format import new_id, sse_event, stream_chunk

        model = model or self.default_model
        request = {
            "model": model,
            "messages": messages,
            "tools": tools,
            "tool_choice": tool_choice,
            "stream": True,
        }
        request_id, target = self._start("stream", request, conversation_id)
        finished = False
        emitted = False
        try:
            while not finished:
                try:
                    frame = target.get(timeout=self._timeout)
                except queue.Empty as exc:
                    raise ProviderError("WebSocket stream request timed out") from exc
                kind = frame.get("type")
                if kind == "chunk" and isinstance(frame.get("data"), dict):
                    emitted = True
                    yield sse_event(frame["data"])
                elif kind == "done":
                    finished = True
                elif kind == "error":
                    if emitted:
                        error = frame.get("error") if isinstance(frame.get("error"), dict) else {}
                        message = str(error.get("message") or "WebSocket stream failed")
                        finished = True
                        yield sse_event(stream_chunk(
                            new_id(), int(time.time()), model,
                            {"content": f"\n[error: {message}]"}, finish="error"
                        ))
                    else:
                        raise self._error(frame)
                else:
                    raise ProviderError(f"Unexpected WebSocket stream frame: {kind!r}")
            yield "data: [DONE]\n\n"
        finally:
            self._forget(request_id)
            if not finished:
                self._cancel(request_id)

    def close(self):
        ws = self._ws
        if ws is not None:
            self._drop_connection(ws, "WebSocket provider closed")
```

- [ ] **Step 5: Run the tests to verify they pass**

Run: `pytest tests/test_websocket_provider.py -q`
Expected: all 16 tests pass.

- [ ] **Step 6: Commit**

```bash
git add requirements.txt server/config.py copilot/providers/websocket_provider.py tests/test_websocket_provider.py
git commit -m "feat: add persistent WebSocket provider with request-ID correlation"
```

---

### Task 2: Server registration, model config, docs, and router integration

**Files:**
- Modify: `server/api.py` (import + registry entry)
- Modify: `config/models.json` (provider entry)
- Modify: `README.md` (new section between the `---` at line 192 and `## Command line`)
- Modify: `tests/test_websocket_provider.py` (append two integration tests)

**Interfaces:**
- Consumes: `WebSocketProvider` from Task 1; `Router.from_priority_list(providers, token_tracker=None)`; `build_router()` in `server/api.py`.
- Produces: `websocket` selectable via `PROVIDER_PRIORITY`; router-level chat/stream verified through the fake peer.

- [ ] **Step 1: Write the failing integration tests**

Append to `tests/test_websocket_provider.py`:

```python
def test_router_chat_and_stream(ws_env, provider):
    def handler(fake, frame):
        if frame["type"] == "chat":
            fake.inbound.put(json.dumps(result_frame(frame)))
        elif frame["type"] == "stream":
            fake.inbound.put(json.dumps(chunk_frame(frame, "hi")))
            fake.inbound.put(json.dumps({"id": frame["id"], "type": "done"}))

    ws_env["handler"] = handler
    router = Router.from_priority_list([provider])
    assert router.chat(_MESSAGES)["choices"][0]["message"]["content"] == "hi"
    frames = list(router.stream(_MESSAGES))
    assert sse_payload(frames[0])["choices"][0]["delta"]["content"] == "hi"
    assert frames[-1] == "data: [DONE]\n\n"


def test_build_router_registers_websocket(monkeypatch, ws_env):
    import server.api as api

    class Unavailable:
        def __init__(self, *args, **kwargs):
            pass

        def is_available(self):
            return False

    for attr in (
        "CopilotProvider", "OllamaProvider", "OpenAIProvider", "OpenRouterProvider",
        "GoogleProvider", "NvidiaProvider", "OpencodeZenProvider",
    ):
        monkeypatch.setattr(api, attr, Unavailable)
    monkeypatch.setattr(
        api.config, "get",
        lambda key, *a: "websocket" if key == "PROVIDER_PRIORITY" else None,
    )
    router = api.build_router()
    assert any(p.label == "WebSocket" for p in router._providers.values())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_websocket_provider.py -q -k router`
Expected: 1 failure — `test_build_router_registers_websocket` finds no `WebSocket` provider. `test_router_chat_and_stream` already passes because the provider itself was implemented in Task 1.

- [ ] **Step 3: Register the provider**

In `server/api.py`, add the import next to the other provider imports:

```python
from copilot.providers.websocket_provider import WebSocketProvider
```

In `build_router()`, add this entry to the `registry` dict:

```python
        "websocket": lambda: WebSocketProvider(),
```

In `config/models.json`, add the provider entry after the `"opencode"` entry:

```json
  "websocket": {
    "copilot": "copilot"
  }
```

- [ ] **Step 4: Document setup and protocol**

Insert this section into `README.md` between the `---` at line 192 and `## Command line`:

```markdown
## WebSocket provider (push/pull)

The local server can route chat requests to an external server over a single persistent WebSocket connection. Set:

| Env var | Default | Meaning |
| --- | --- | --- |
| `WEBSOCKET_URL` | empty | `ws://` or `wss://` endpoint; empty disables the provider |
| `WEBSOCKET_API_KEY` | empty | Optional Bearer token sent on connect |
| `WEBSOCKET_MODELS` | `copilot` | Comma-separated model IDs |
| `WEBSOCKET_TIMEOUT` | `60` | Connect/receive timeout in seconds |

Enable it with `PROVIDER_PRIORITY=websocket,...` and a `websocket` entry in `config/models.json`. `POST /v1/chat/completions` then works unchanged, including `"stream": true`.

All frames are JSON and carry a request `id`, so concurrent calls share one socket:

- Client → server: `{"id": "...", "type": "chat"|"stream", "conversation_id": null, "request": {"model": "copilot", "messages": [...], "tools": null, "tool_choice": null, "stream": false}}`. Cancellation: `{"id": "...", "type": "cancel"}`.
- Server → client: `{"id": "...", "type": "result", "data": <chat.completion>}` for `chat`; `{"id": "...", "type": "chunk", "data": <chat.completion.chunk>}` frames followed by `{"id": "...", "type": "done"}` for `stream`.
- Errors: `{"id": "...", "type": "error", "error": {"message": "...", "type": "...", "code": "..."}}`. Rate-limit codes trigger router failover.
```

Also add `WebSocket provider (push/pull)` to the README table of contents immediately after `Usage 2: As an OpenAI-compatible server`.

- [ ] **Step 5: Run all tests**

Run: `pytest tests/test_websocket_provider.py -q`
Expected: all 18 provider tests pass.

Then run: `pytest -q`
Expected: no new failures from this plan. Note: `tests/test_router.py` is pre-existing and stale — it calls `Router([p1, p2])` while the current `Router.__init__` requires four arguments — so failures there are unrelated; do not modify those tests in this plan.

- [ ] **Step 6: Commit**

```bash
git add server/api.py config/models.json README.md tests/test_websocket_provider.py
git commit -m "feat: register WebSocket provider and document protocol"
```
