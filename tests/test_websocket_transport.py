"""Tests for WebSocketTransport (persistent push/pull protocol)."""

import json
import queue
import threading

import pytest
import websocket

# Import server first: copilot.providers -> server.config would otherwise be circular.
from server.router import Router
from copilot.driver import ProviderError, ResourceExhausted
from copilot.providers import websocket_transport as wt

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
    monkeypatch.setattr(wt.websocket, "create_connection", factory)
    return state


@pytest.fixture
def transport(ws_env):
    t = wt.WebSocketTransport()
    yield t
    t.close()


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
    monkeypatch.setattr(wt.config, "get", lambda key, *a: None)
    assert wt.WebSocketTransport().is_available() is False


def test_is_available_with_url(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    assert wt.WebSocketTransport().is_available() is True


def test_list_models_default(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    monkeypatch.delenv("WEBSOCKET_MODELS", raising=False)
    monkeypatch.setattr(wt.config, "get", lambda key, *a: None)
    ids = [m["id"] for m in wt.WebSocketTransport().list_models()]
    assert ids == ["copilot"]


def test_list_models_custom(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    monkeypatch.setenv("WEBSOCKET_MODELS", "a, b")
    ids = [m["id"] for m in wt.WebSocketTransport().list_models()]
    assert ids == ["a", "b"]


def test_chat_returns_result(ws_env, transport):
    ws_env["handler"] = lambda fake, frame: fake.inbound.put(json.dumps(result_frame(frame)))
    result = transport.chat(_MESSAGES)
    assert result["choices"][0]["message"]["content"] == "hi"
    sent = ws_env["created"][0].sent
    assert sent[0]["type"] == "chat"
    assert sent[0]["request"]["messages"] == _MESSAGES
    assert sent[0]["request"]["stream"] is False
    assert len(ws_env["created"]) == 1  # connection is reused


def test_concurrent_requests_correlate_by_id(ws_env, transport):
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
        outputs[n] = transport.chat(
            [{"role": "user", "content": f"msg-{n}"}]
        )["choices"][0]["message"]["content"]

    threads = [threading.Thread(target=run, args=(n,)) for n in (1, 2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=5)
    assert all(not t.is_alive() for t in threads)
    assert outputs == {1: "msg-1", 2: "msg-2"}


def test_chat_error_frame_maps_to_provider_error(ws_env, transport):
    def handler(fake, frame):
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error", "error": {"message": "boom"}
        }))

    ws_env["handler"] = handler
    with pytest.raises(ProviderError, match="boom"):
        transport.chat(_MESSAGES)


def test_rate_limit_error_maps_to_resource_exhausted(ws_env, transport):
    def handler(fake, frame):
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error",
            "error": {"message": "slow down", "code": "rate_limit_exceeded"},
        }))

    ws_env["handler"] = handler
    with pytest.raises(ResourceExhausted, match="slow down"):
        transport.chat(_MESSAGES)


def test_connection_failure_maps_to_provider_error(monkeypatch, transport):
    def refuse(*args, **kwargs):
        raise ConnectionError("refused")

    monkeypatch.setattr(wt.websocket, "create_connection", refuse)
    with pytest.raises(ProviderError, match="refused"):
        transport.chat(_MESSAGES)


def test_invalid_url_scheme(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "http://example.test")
    monkeypatch.setattr(wt.config, "get", lambda key, *a: None)
    t = wt.WebSocketTransport()
    with pytest.raises(ProviderError, match="Invalid WEBSOCKET_URL scheme"):
        t.chat(_MESSAGES)


def test_chat_timeout_maps_to_provider_error(monkeypatch):
    monkeypatch.setenv("WEBSOCKET_URL", "ws://example.test/ws")
    monkeypatch.setenv("WEBSOCKET_TIMEOUT", "0.2")
    monkeypatch.setattr(wt.config, "get", lambda key, *a: None)
    fake = FakeWebSocket()
    monkeypatch.setattr(wt.websocket, "create_connection", lambda *a, **k: fake)
    t = wt.WebSocketTransport()
    try:
        with pytest.raises(ProviderError, match="timed out"):
            t.chat(_MESSAGES)
    finally:
        t.close()


def test_stream_chunks_then_done(ws_env, transport):
    def handler(fake, frame):
        if frame["type"] != "stream":
            return
        fake.inbound.put(json.dumps(chunk_frame(frame, "hel")))
        fake.inbound.put(json.dumps(chunk_frame(frame, "lo")))
        fake.inbound.put(json.dumps({"id": frame["id"], "type": "done"}))

    ws_env["handler"] = handler
    frames = list(transport.stream(_MESSAGES))
    assert len(frames) == 3
    assert sse_payload(frames[0])["choices"][0]["delta"]["content"] == "hel"
    assert sse_payload(frames[1])["choices"][0]["delta"]["content"] == "lo"
    assert frames[2] == "data: [DONE]\n\n"
    assert ws_env["created"][0].sent[0]["request"]["stream"] is True


def test_stream_error_before_chunks_raises(ws_env, transport):
    def handler(fake, frame):
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error", "error": {"message": "boom"}
        }))

    ws_env["handler"] = handler
    with pytest.raises(ProviderError, match="boom"):
        list(transport.stream(_MESSAGES))


def test_stream_error_after_chunks_emits_error_chunk(ws_env, transport):
    def handler(fake, frame):
        fake.inbound.put(json.dumps(chunk_frame(frame, "partial")))
        fake.inbound.put(json.dumps({
            "id": frame["id"], "type": "error", "error": {"message": "bad upstream"}
        }))

    ws_env["handler"] = handler
    frames = list(transport.stream(_MESSAGES))
    assert sse_payload(frames[0])["choices"][0]["delta"]["content"] == "partial"
    error_chunk = sse_payload(frames[1])
    assert error_chunk["choices"][0]["finish_reason"] == "error"
    assert "bad upstream" in error_chunk["choices"][0]["delta"]["content"]
    assert frames[2] == "data: [DONE]\n\n"


def test_stream_cancel_on_early_exit(ws_env, transport):
    def handler(fake, frame):
        if frame["type"] == "stream":
            fake.inbound.put(json.dumps(chunk_frame(frame, "partial")))

    ws_env["handler"] = handler
    gen = transport.stream(_MESSAGES)
    assert sse_payload(next(gen))["choices"][0]["delta"]["content"] == "partial"
    gen.close()
    sent = ws_env["created"][0].sent
    assert sent[-1]["type"] == "cancel"
    assert sent[-1]["id"] == sent[0]["id"]


def test_reconnect_after_reader_failure(ws_env, transport):
    ws_env["fail_first_recv"] = 1
    with pytest.raises(ProviderError, match="socket died"):
        transport.chat(_MESSAGES)
    ws_env["handler"] = lambda fake, frame: fake.inbound.put(json.dumps(result_frame(frame)))
    assert transport.chat(_MESSAGES)["choices"][0]["message"]["content"] == "hi"
    assert len(ws_env["created"]) == 2


def test_malformed_frame_is_ignored(ws_env, transport):
    def handler(fake, frame):
        fake.inbound.put("not json")
        fake.inbound.put(json.dumps(result_frame(frame)))

    ws_env["handler"] = handler
    assert transport.chat(_MESSAGES)["choices"][0]["message"]["content"] == "hi"


def test_chat_after_close_does_not_reconnect(ws_env):
    t = wt.WebSocketTransport()
    t.close()
    with pytest.raises(ProviderError, match="closed"):
        t.chat(_MESSAGES)
    assert ws_env["created"] == []


def test_cancel_after_close_does_not_reconnect(ws_env):
    def handler(fake, frame):
        if frame["type"] == "stream":
            fake.inbound.put(json.dumps(chunk_frame(frame, "partial")))

    ws_env["handler"] = handler
    t = wt.WebSocketTransport()
    gen = t.stream(_MESSAGES)
    assert sse_payload(next(gen))["choices"][0]["delta"]["content"] == "partial"
    t.close()
    gen.close()
    assert len(ws_env["created"]) == 1


def test_router_routes_through_transport(ws_env, transport):
    """Router chat/stream go through the transport when available."""
    def handler(fake, frame):
        if frame["type"] == "chat":
            fake.inbound.put(json.dumps(result_frame(frame)))
        elif frame["type"] == "stream":
            fake.inbound.put(json.dumps(chunk_frame(frame, "hi")))
            fake.inbound.put(json.dumps({"id": frame["id"], "type": "done"}))

    ws_env["handler"] = handler
    router = Router.from_priority_list([], websocket_transport=transport)
    assert router.chat(_MESSAGES)["choices"][0]["message"]["content"] == "hi"
    frames = list(router.stream(_MESSAGES))
    assert sse_payload(frames[0])["choices"][0]["delta"]["content"] == "hi"
    assert frames[-1] == "data: [DONE]\n\n"


def test_router_falls_back_to_providers_when_transport_unavailable():
    """Router falls back to providers when transport is not available."""
    class FakeProvider:
        label = "fake"
        url = "http://fake"
        working = True
        supports_stream = True
        default_model = "fake-model"
        needs_auth = False

        def __init__(self):
            self._lock = __import__("threading").Lock()

        def is_available(self):
            return True

        def list_models(self):
            return [{"id": "fake-model", "object": "model", "created": 0, "owned_by": "fake"}]

        def chat(self, messages, tools=None, tool_choice=None, conversation_id=None):
            return {"id": "chatcmpl-fake", "model": "fake-model", "choices": [{"message": {"content": "provider-reply"}}]}

        def stream(self, messages, tools=None, tool_choice=None, conversation_id=None):
            from server.openai_format import new_id, sse_event, stream_chunk
            cid = new_id()
            created = int(__import__("time").time())
            yield sse_event(stream_chunk(cid, created, "fake-model", {"content": "provider-stream"}))
            yield "data: [DONE]\n\n"

    router = Router.from_priority_list([FakeProvider()], websocket_transport=None)
    result = router.chat(_MESSAGES)
    assert result["choices"][0]["message"]["content"] == "provider-reply"
    frames = list(router.stream(_MESSAGES))
    assert sse_payload(frames[0])["choices"][0]["delta"]["content"] == "provider-stream"
    assert frames[-1] == "data: [DONE]\n\n"
