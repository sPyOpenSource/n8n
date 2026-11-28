# Design Spec: WebSocket Provider (Persistent Push/Pull)

Date: 2026-11-28
Status: Approved

## Goal

Add a generic WebSocket-backed provider that connects to an external server over one persistent, bidirectional connection. The existing OpenAI-compatible `POST /v1/chat/completions` endpoint must serve requests through this provider (individually or in a failover chain) without changing its public API.

## Scope

- **Target:** a new provider in `copilot/providers/`, registered in the server router.
- **Architecture:** persistent duplex socket; client pushes requests with unique IDs, server pushes responses with the same IDs; concurrent requests are correlated by ID.
- **Constraints:** no change to HTTP routes, schemas, or other providers; no live external server needed for tests.

## Architecture

### Provider

`copilot/providers/websocket_provider.py` defines `WebSocketProvider(AbstractProvider)`:

- `label = "WebSocket"`, `default_model = "copilot"`, `supports_stream = True`, `needs_auth = False` (the API key is optional).
- Implements `is_available()`, `list_models()`, `chat()`, `stream()`, and `close()`.
- Uses the synchronous `websocket-client` library (`websocket.create_connection`), matching the existing synchronous provider interface.

### Connection lifecycle

- The connection is established lazily on first `chat()`/`stream()` call, with `WEBSOCKET_TIMEOUT` as the connection and per-frame receive timeout.
- Optional `Authorization: Bearer <WEBSOCKET_API_KEY>` header is sent on connect when a key is configured.
- A single daemon reader thread receives frames, decodes JSON, and dispatches each frame to the pending request queue keyed by the frame's `id`.
- All socket writes are serialized with a lock (`websocket-client` does not support concurrent sends). The pending-request map is also lock-protected.
- Malformed JSON frames are logged and ignored; they do not tear down the connection. On transport-level read failure, connection loss, or reader-thread exit: fail every pending request with `ProviderError`, clear the map, drop the connection. The next call reconnects from scratch.
- `close()` sends a close handshake, stops the reader thread, fails pending requests, and clears the connection. It is used by tests and can be called on shutdown; no process-level hook is required for v1.

### Request flow

1. Caller invokes `chat()` or `stream()` with OpenAI messages, tools, tool choice, and optional conversation ID.
2. Provider generates a UUID request ID, registers a `queue.Queue` under that ID, then pushes one request frame.
3. `chat()` waits for exactly one `result` or `error` frame with its ID, returns the completion dict, and unregisters the queue.
4. `stream()` yields one SSE event (`data: {...}\n\n`, via `server.openai_format.sse_event`) per `chunk` frame, then `data: [DONE]\n\n` on the `done` frame. It unregisters its queue in a `finally` block; early consumer exit sends a `cancel` frame so the external server can stop producing.
5. Any unmatched IDs, malformed frames, or frames of unexpected type are ignored by the reader, while errors with a known ID are surfaced only to that request.

### Wire protocol

Outbound frames (client → external server):

```json
{"id": "<uuid>", "type": "chat", "conversation_id": null,
 "request": {"model": "copilot", "messages": [], "tools": null,
             "tool_choice": null, "stream": false}}
```

`stream` requests use `"type": "stream"` and `"stream": true`. Cancellation is `{"id": "<uuid>", "type": "cancel"}`.

Inbound frames (external server → client), all carrying the request `id`:

| Frame | Meaning |
|-------|---------|
| `{"id": "...", "type": "result", "data": <OpenAI completion>}` | Final reply for a `chat` request |
| `{"id": "...", "type": "chunk", "data": <OpenAI completion chunk>}` | One streaming delta |
| `{"id": "...", "type": "done"}` | End of a `stream` request |
| `{"id": "...", "type": "error", "error": {"message": ..., "type": ..., "code": ...}}` | Request failed |

### Error handling and failover

- Server error frames raise `ProviderError`; error type/code containing `rate_limit`/`429` raises `ResourceExhausted`.
- Connection failures, timeouts, malformed replies, and lost connections raise `ProviderError`.
- Both are exceptions the router already catches, so failover to other providers continues to work unchanged.
- Streaming errors that occur after chunks have been yielded are emitted as an SSE chunk with `finish_reason: "error"` and then `[DONE]`, matching existing provider behaviour.

## Configuration

| Key | Default | Type | Meaning |
|-----|---------|------|---------|
| `WEBSOCKET_URL` | `""` | str | `ws://` or `wss://` endpoint; empty means unavailable |
| `WEBSOCKET_API_KEY` | `""` | str | Optional Bearer token sent on connect |
| `WEBSOCKET_MODELS` | `copilot` | str | Comma-separated model IDs exposed by the provider |
| `WEBSOCKET_TIMEOUT` | `60` | int | Connection/receive timeout in seconds |

Values are read from `os.environ` first with `config.get()` fallback, matching other providers; `WEBSOCKET_TIMEOUT` is converted to `float` at read time because env values are strings. Only `ws://` and `wss://` schemes are accepted. The provider is skipped by `build_router()` when no URL is configured.

To enable: add `websocket` to `PROVIDER_PRIORITY` and add a `websocket` entry to `config/models.json` for model mapping.

## Integration

### Files created

| File | Purpose |
|------|---------|
| `copilot/providers/websocket_provider.py` | Provider, connection manager, reader thread, protocol handling |
| `tests/test_websocket_provider.py` | Unit tests with an injected fake connection |

### Files changed

| File | Change |
|------|--------|
| `requirements.txt` | Add `websocket-client>=1.7` |
| `server/config.py` | Add the four `WEBSOCKET_*` keys to `DEFAULTS` |
| `server/api.py` | Register `websocket` in the provider registry |
| `config/models.json` | Add provider entry for model mapping |
| `README.md` | Document setup, env vars, and wire protocol |

### Files unchanged

`server/router.py`, `server/schemas.py`, `server/openai_format.py`, HTTP routes, other providers, and `copilot/client.py`.

## Testing

`tests/test_websocket_provider.py` patches `websocket.create_connection` with a fake in-memory peer exposing `send()`, `recv()`, and context-manager methods. Tests cover:

- Availability with and without `WEBSOCKET_URL`; model listing from `WEBSOCKET_MODELS`.
- `chat()` returns the completion from a `result` frame.
- Concurrent requests with different IDs receive their own results.
- `stream()` emits ordered SSE chunks followed by `[DONE]`.
- Early stream exit sends a `cancel` frame and unregisters the queue.
- Error frames map to `ProviderError`/`ResourceExhausted`; connection failures map to `ProviderError`.
- Reader-thread failure fails pending requests and a later call reconnects.

Verification: `python -m pytest tests/test_websocket_provider.py` plus the full existing suite to confirm no regressions.

## Trade-offs

- **Pros:** one socket for all requests, low per-request overhead, natural push/pull streaming, request correlation supports concurrency, fits the existing router and endpoint unchanged.
- **Cons:** stateful connection and reader thread add lifecycle complexity; requires the external server to implement this specific JSON envelope protocol; cancellation is best-effort because it depends on the server honouring `cancel` frames.
- **Deferred:** automatic reconnection retries within a single request, binary frames, authentication beyond a static Bearer token, explicit multi-socket pooling.
