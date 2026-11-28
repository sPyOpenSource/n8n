"""Tests for WebSocketProvider (persistent push/pull protocol)."""

import json
import queue
import threading

import pytest
import websocket

# Import server first: copilot.providers -> server.config would otherwise be circular.
from server.router import Router
from copilot.driver import ResourceExhausted
from copilot.providers import websocket_provider as wsp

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


def test_malformed_frame_is_ignored(ws_env, provider):
    def handler(fake, frame):
        fake.inbound.put("not json")
        fake.inbound.put(json.dumps(result_frame(frame)))

    ws_env["handler"] = handler
    assert provider.chat(_MESSAGES)["choices"][0]["message"]["content"] == "hi"


def test_chat_after_close_does_not_reconnect(ws_env):
    p = wsp.WebSocketProvider()
    p.close()
    with pytest.raises(wsp.ProviderError, match="closed"):
        p.chat(_MESSAGES)
    assert ws_env["created"] == []


def test_cancel_after_close_does_not_reconnect(ws_env):
    def handler(fake, frame):
        if frame["type"] == "stream":
            fake.inbound.put(json.dumps(chunk_frame(frame, "partial")))

    ws_env["handler"] = handler
    p = wsp.WebSocketProvider()
    gen = p.stream(_MESSAGES)
    assert sse_payload(next(gen))["choices"][0]["delta"]["content"] == "partial"
    p.close()
    gen.close()
    assert len(ws_env["created"]) == 1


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
