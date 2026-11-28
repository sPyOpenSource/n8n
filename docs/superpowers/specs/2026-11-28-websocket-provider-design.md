# Design Spec: WebSocket Transport (Router-Level Push/Pull)

Date: 2026-11-28
Status: Approved

## Goal

Add a WebSocket transport that the router owns as its connection to an external server. All `POST /v1/chat/completions` requests flow through the persistent WebSocket connection, with the provider pool as fallback on transport failure. The public HTTP API is unchanged.

## Scope

- **Target:** a new transport in `copilot/providers/websocket_transport.py`, owned by the router (not registered as a provider).
- **Architecture:** persistent duplex socket; router pushes requests with unique IDs, server pushes responses with the same IDs; concurrent requests are correlated by ID.
- **Constraints:** no change to HTTP routes, schemas, or other providers; the transport is not a provider in the pool; no live external server needed for tests.

## Architecture

### Transport

`copilot/providers/websocket_transport.py` defines `WebSocketTransport`:

- NOT an `AbstractProvider`. Standalone class with `label = "WebSocket"`, `default_model = "copilot"`, `needs_auth = False`.
- Implements `is_available()`, `list_models()`, `chat()`, `stream()`, and `close()`.
- Uses the synchronous `websocket-client` library (`websocket.create_connection`), matching the existing synchronous provider interface.

### Connection lifecycle

- The connection is established lazily on first `chat()`/`stream()` call, with `WEBSOCKET_TIMEOUT` as the connection and per-frame receive timeout.
- A single daemon reader thread receives frames, decodes JSON, and dispatches each frame to the pending request queue keyed by the frame's `id`.
- All socket writes are serialized with a lock (`websocket-client` does not support concurrent sends). The pending-request map is also lock-protected.
- Malformed JSON frames are logged and ignored; they do not tear down the connection. On transport-level read failure, connection loss, or reader-thread exit: fail every pending request with `ProviderError`, clear the map, drop the connection. The next call reconnects from scratch.
- `close()` sends a close handshake, stops the reader thread, fails pending requests, and clears the connection. It is used by tests and can be called on shutdown; no process-level hook is required for v1.

### Request flow (router → transport)

1. `Router.chat()`/`Router.stream()` checks if `websocket_transport` is available. If so, routes through the transport; otherwise falls back to the provider pool.
2. Transport generates a UUID request ID, registers a `queue.Queue` under that ID, then pushes one request frame.
3. `chat()` waits for exactly one `result` or `error` frame with its ID, returns the completion dict, and unregisters the queue.
4. `stream()` yields one SSE event (`data: {...}\n\n`, via `server.openai_format.sse_event`) per `chunk` frame, then `data: [DONE]\n\n` on the `done` frame. It unregisters its queue in a `finally` block; early consumer exit sends a `cancel` frame so the external server can stop producing.
5. Any unmatched IDs, malformed frames, or frames of unexpected type are ignored by the reader, while errors with a known ID are surfaced only to that request.

### Wire protocol

Outbound frames (router → external server):

```json
{"id": "<uuid>", "type": "chat", "conversation_id": null,
 "request": {"model": "copilot", "messages": [], "tools": null,
             "tool_choice": null, "stream": false}}
```

`stream` requests use `"type": "stream"` and `"stream": true`. Cancellation is `{"id": "<uuid>", "type": "cancel"}`.

Inbound frames (external server → router), all carrying the request `id`:

| Frame | Meaning |
|-------|---------|
| `{"id": "...", "type": "result", "data": <OpenAI completion>}` | Final reply for a `chat` request |
| `{"id": "...", "type": "chunk", "data": <OpenAI completion chunk>}` | One streaming delta |
| `{"id": "...", "type": "done"}` | End of a `stream` request |
| `{"id": "...", "type": "error", "error": {"message": ..., "type": ..., "code": ...}}` | Request failed |

### Error handling and failover

- Server error frames raise `ProviderError`; error type/code containing `rate_limit`/`429` raises `ResourceExhausted`.
- Connection failures, timeouts, malformed replies, and lost connections raise `ProviderError`.
- When the transport fails, the router falls back to the provider pool. When both fail, the router returns its normal 503 stub / SSE error.

## Configuration

| Key | Default | Type | Meaning |
|-----|---------|------|---------|
| `WEBSOCKET_URL` | `""` | str | `ws://` or `wss://` endpoint; empty disables the transport (opt-in) |
| `WEBSOCKET_MODELS` | `copilot` | str | Comma-separated model IDs exposed by the transport |
| `WEBSOCKET_TIMEOUT` | `60` | int | Connection/receive timeout in seconds |

Values are read from `os.environ` first with `config.get()` fallback; `WEBSOCKET_TIMEOUT` is converted to `float` at read time because env values are strings. Only `ws://` and `wss://` schemes are accepted. The transport is skipped by `build_router()` when no URL is configured.

To enable: set `WEBSOCKET_URL` (env or config). No `PROVIDER_PRIORITY` change and no `config/models.json` entry needed — the transport is not a provider.

## Integration

### Files created

| File | Purpose |
|------|---------|
| `copilot/providers/websocket_transport.py` | Transport, connection manager, reader thread, protocol handling |
| `tests/test_websocket_transport.py` | Unit tests with an injected fake connection |
| `examples/07_websocket_mock_server.py` | Mock external server speaking the push/pull protocol |
| `examples/08_websocket_end_to_end.py` | End-to-end demo: mock server + router routing through transport |

### Files changed

| File | Change |
|------|--------|
| `requirements.txt` | Add `websocket-client>=1.7`, `websockets>=12.0` (mock server) |
| `server/config.py` | Add `WEBSOCKET_URL`, `WEBSOCKET_MODELS`, `WEBSOCKET_TIMEOUT` to `DEFAULTS` |
| `server/router.py` | Accept `websocket_transport` param; route chat/stream through it when available |
| `server/api.py` | Create `WebSocketTransport` when `WEBSOCKET_URL` configured; pass to router |
| `config/models.json` | Removed `websocket` provider entry (no longer a provider) |
| `README.md` | Document transport setup, env vars, and wire protocol |

### Files unchanged

`server/schemas.py`, `server/openai_format.py`, HTTP routes, other providers, `copilot/client.py`, `copilot/providers/websocket_provider.py` (deleted).

## Testing

`tests/test_websocket_transport.py` patches `websocket.create_connection` with a fake in-memory peer exposing `send()`, `recv()`, and context-manager methods. Tests cover:

- Availability with and without `WEBSOCKET_URL`; model listing from `WEBSOCKET_MODELS`.
- `chat()` returns the completion from a `result` frame.
- Concurrent requests with different IDs receive their own results.
- `stream()` emits ordered SSE chunks followed by `[DONE]`.
- Early stream exit sends a `cancel` frame and unregisters the queue.
- Error frames map to `ProviderError`/`ResourceExhausted`; connection failures map to `ProviderError`.
- Reader-thread failure fails pending requests and a later call reconnects.
- Router routes chat/stream through transport when available; falls back to providers when transport is `None`.

Verification: `python -m pytest tests/test_websocket_transport.py` plus the full existing suite to confirm no regressions.

## Trade-offs

- **Pros:** one socket for all requests, low per-request overhead, natural push/pull streaming, request correlation supports concurrency, router fallback to providers on transport failure, HTTP API unchanged.
- **Cons:** stateful connection and reader thread add lifecycle complexity; requires the external server to implement this specific JSON envelope protocol; cancellation is best-effort because it depends on the server honouring `cancel` frames.
- **Deferred:** automatic reconnection retries within a single request, binary frames, authentication beyond a static Bearer token, explicit multi-socket pooling, WebSocket server endpoint on the local API.
