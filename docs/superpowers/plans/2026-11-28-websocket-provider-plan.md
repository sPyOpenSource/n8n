# WebSocket Transport Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a WebSocket transport that the router owns as its connection to an external server. All `POST /v1/chat/completions` requests flow through the persistent WebSocket connection, with the provider pool as fallback on failure.

**Architecture:** `WebSocketTransport` (standalone, NOT an AbstractProvider) uses `websocket-client` for a lazily opened socket plus a daemon reader thread. Requests get UUIDs; the reader dispatches pushed frames to per-request queues by ID. `chat()` returns one completion; `stream()` converts pushed chunk frames into SSE chunks. The router routes through the transport when available, falling back to providers.

**Tech Stack:** Python 3.10+, FastAPI, `websocket-client>=1.7`, `websockets>=12.0` (mock server example), pytest

## Global Constraints

- One persistent `ws://`/`wss://` connection per transport instance; lazily created; one daemon reader thread; all writes serialized under `self._write_lock`.
- Wire protocol: outbound `{"id": str, "type": "chat"|"stream"|"cancel", "conversation_id": str|null, "request": {...}}`; inbound `{"id": str, "type": "result"|"chunk"|"done"|"error", ...}`.
- Errors: server error frames and transport failures become `ProviderError`; rate-limit errors become `ResourceExhausted` so the router fails over to providers.
- Config keys come from `os.environ` first with `config.get()` fallback; `WEBSOCKET_TIMEOUT` is converted to `float`; a blank `WEBSOCKET_URL` means unavailable.
- Router compatibility: `server/router.py` calls `transport.chat(messages, tools=..., tool_choice=..., conversation_id=...)` **without** `model`. Transport methods must declare `model=None` and use `model or self.default_model`.
- Tests must not need a live WebSocket server: patch `websocket.create_connection` with the `FakeWebSocket` defined in Task 1.
- The untracked file `hybrid_search.py` is unrelated user work; never stage, modify, or delete it.

---

### Task 1: WebSocket transport core and tests

**Files:**
- Create: `copilot/providers/websocket_transport.py`
- Create: `tests/test_websocket_transport.py`
- Modify: `requirements.txt` (add `websocket-client>=1.7` and `websockets>=12.0`)
- Modify: `server/config.py` (`DEFAULTS`, add `WEBSOCKET_URL`, `WEBSOCKET_MODELS`, `WEBSOCKET_TIMEOUT`)

**Interfaces:**
- Consumes: `ProviderError` / `ResourceExhausted` (`copilot/driver.py`), `sse_event` / `stream_chunk` / `new_id` (`server/openai_format.py`), `config` (`server/config.py`).
- Produces: `WebSocketTransport()` with `is_available() -> bool`, `list_models() -> list[dict]`, `chat(messages, model=None, tools=None, tool_choice=None, conversation_id=None) -> dict`, `stream(...) -> Generator[str, None, None]`, `close() -> None`; attributes `_url`, `_timeout`, `_models`, `_ws`, `_reader`, `_pending`, `_write_lock`, `_state_lock`, `_closed`.

- [ ] **Step 1: Add the dependency and prepare the test environment**

Append to `requirements.txt`:

```text
websocket-client>=1.7
websockets>=12.0
```

Run:

```bash
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements.txt pytest
```

Expected: install completes without errors. Use Python 3.13: the base interpreter is 3.14, where the installed `curl_cffi` binary fails to import (`symbol not found in flat namespace '_CFArrayAppendValue'`), and it has no pytest. All later `pytest` commands assume this activated venv.

- [ ] **Step 2: Write the failing tests**

Create `tests/test_websocket_transport.py` with tests covering availability, models, chat result, concurrent ID correlation, error mapping, rate limit, connection failure, invalid scheme, timeout, stream chunks/done, stream error before/after chunks, cancel on early exit, reconnect after reader failure, malformed frame ignored, close doesn't reconnect, and router integration (transport routes + fallback to providers).

- [ ] **Step 3: Run tests to verify they fail**

Run: `pytest tests/test_websocket_transport.py -q`
Expected: collection error `ModuleNotFoundError: No module named 'copilot.providers.websocket_transport'`.

- [ ] **Step 4: Add config keys and implement the transport**

Add to `server/config.py` `DEFAULTS` (after `"OPENCODE_ZEN_BASE_URL"`):

```python
            "WEBSOCKET_URL": "",
            "WEBSOCKET_MODELS": "copilot",
            "WEBSOCKET_TIMEOUT": 60,
```

Create `copilot/providers/websocket_transport.py` with the complete transport implementation.

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/test_websocket_transport.py -q`
Expected: all tests pass.

- [ ] **Step 6: Commit**

```bash
git add requirements.txt server/config.py copilot/providers/websocket_transport.py tests/test_websocket_transport.py
git commit -m "feat: add WebSocket transport as router transport"
```

---

### Task 2: Router integration, server wiring, and docs

**Files:**
- Modify: `server/router.py` (accept `websocket_transport`, route chat/stream through it)
- Modify: `server/api.py` (create `WebSocketTransport`, pass to router, remove provider registration)
- Modify: `config/models.json` (remove `websocket` provider entry)
- Modify: `README.md` (transport docs instead of provider docs)
- Modify: `tests/test_websocket_transport.py` (add router integration tests)
- Create: `examples/07_websocket_mock_server.py`
- Create: `examples/08_websocket_end_to_end.py`

**Interfaces:**
- Consumes: `WebSocketTransport` from Task 1; `Router` from `server/router.py`; `build_router()` from `server/api.py`.
- Produces: Router routes chat/stream through transport when available; falls back to providers on transport failure.

- [ ] **Step 1: Write the failing router integration tests**

Append to `tests/test_websocket_transport.py`:

```python
def test_router_routes_through_transport(ws_env, transport):
    """Router chat/stream go through the transport when available."""
    ...

def test_router_falls_back_to_providers_when_transport_unavailable():
    """Router falls back to providers when transport is not available."""
    ...
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_websocket_transport.py -q -k router`
Expected: 2 failures (router not yet wired to transport).

- [ ] **Step 3: Update server/router.py**

Add `websocket_transport` parameter to `Router.__init__` and `from_priority_list`. In `chat()` and `stream()`, route through transport when available, fall back to providers on failure. In `list_models()`, include transport models.

- [ ] **Step 4: Update server/api.py**

Remove `WebSocketProvider` import and `"websocket"` registry entry. Import `WebSocketTransport`. Create transport instance when `WEBSOCKET_URL` is configured. Pass transport to `Router.from_priority_list()`.

- [ ] **Step 5: Update config/models.json**

Remove the `"websocket"` entry (no longer a provider).

- [ ] **Step 6: Update README.md**

Replace "WebSocket provider" section with "WebSocket transport" section. Update TOC entry.

- [ ] **Step 7: Create example files**

Create `examples/07_websocket_mock_server.py` and `examples/08_websocket_end_to_end.py`.

- [ ] **Step 8: Run all tests**

Run: `pytest tests/test_websocket_transport.py -q` (expect all pass)
Run: `pytest -q` (expect no new failures; pre-existing stale tests unrelated)

- [ ] **Step 9: Commit**

```bash
git add server/router.py server/api.py config/models.json README.md tests/test_websocket_transport.py examples/07_websocket_mock_server.py examples/08_websocket_end_to_end.py
git commit -m "feat: wire WebSocket transport as router transport"
```
