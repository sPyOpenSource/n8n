"""Tests for the hybrid_search fallback in Router.

When every provider is unavailable (or fails), Router should fall back to
the configured ``hybrid_search`` instance instead of returning a 503 stub.
"""

import asyncio
from unittest.mock import patch

import pytest

from server.router import Router
from copilot.providers.base import AbstractProvider


class FakeProvider(AbstractProvider):
    label = "fake"
    url = "http://fake"
    working = True
    supports_stream = True
    default_model = "fake-model"
    needs_auth = False

    def __init__(self, available=True, models=None, chat_side_effect=None,
                 stream_side_effect=None):
        super().__init__()
        self._available = available
        self._models = models or [{"id": self.default_model, "object": "model",
                                   "created": 0, "owned_by": "fake"}]
        self._chat_side_effect = chat_side_effect
        self._stream_side_effect = stream_side_effect

    def is_available(self):
        return self._available

    def list_models(self):
        return self._models

    def chat(self, messages, model=None, tools=None, tool_choice=None,
             conversation_id=None):
        if self._chat_side_effect:
            raise self._chat_side_effect
        return {"id": "chatcmpl-fake", "model": model or self.default_model,
                "choices": [{"message": {"content": str(messages)}}]}

    def stream(self, messages, model=None, tools=None, tool_choice=None,
               conversation_id=None):
        if self._stream_side_effect:
            raise self._stream_side_effect
        yield 'data: {"choices":[]}\n\n'


class MockHybridSearch:
    """Stand-in for hybrid_search.HybridSearch with an async search method."""

    def __init__(self, results=None, error=None):
        self.results = results or [
            {"title": "Result", "url": "http://example.com", "snippet": "content",
             "source": "web", "score": 0.9}
        ]
        self.error = error
        self.calls = []

    async def search(self, query, max_results=10):
        self.calls.append((query, max_results))
        if self.error is not None:
            raise self.error
        return list(self.results)

    async def close(self):
        pass


def _make_router(providers=(), hybrid_search_backend="sqlite",
                 hybrid_search_db_path=":memory:"):
    from server.score_keeper import ScoreKeeper
    from server.selector import ProviderSelector
    from server.health_watcher import HealthWatcher

    return Router(
        providers={p.label: p for p in providers},
        score_keeper=ScoreKeeper(),
        selector=ProviderSelector(),
        health_watcher=HealthWatcher(),
        hybrid_search_backend=hybrid_search_backend,
        hybrid_search_db_path=hybrid_search_db_path,
    )


_MESSAGES = [{"role": "user", "content": "hello world"}]


def _mock_create_hybrid_search(mock_hs):
    """Patch ``hybrid_search.create_hybrid_search`` to return ``mock_hs``."""
    async def factory(backend="sqlite", db_path=":memory:"):
        return mock_hs
    return patch("server.router.create_hybrid_search", factory)


# --- Test 1: no hybrid_search_backend -> 503 stub preserved -----------------

def test_no_hybrid_search_returns_503_when_no_providers():
    r = _make_router(providers=(), hybrid_search_backend=None)
    result = r.chat(_MESSAGES)
    assert "error" in result
    assert result["error"]["code"] == "provider_outage"


# --- Test 2: hybrid_search used for chat when no providers ------------------

def test_hybrid_search_chat_fallback_when_no_providers():
    hybrid = MockHybridSearch()
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=())
        result = r.chat(_MESSAGES)

    assert "error" not in result
    choices = result["choices"]
    assert len(choices) == 1
    content = choices[0]["message"]["content"]
    assert "Result" in content
    assert "http://example.com" in content
    assert "content" in content
    assert "web" in content
    assert result["model"] == "hybrid-search"


# --- Test 3: hybrid_search used for stream when no providers ----------------

def test_hybrid_search_stream_fallback_when_no_providers():
    hybrid = MockHybridSearch()
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=())
        chunks = list(r.stream(_MESSAGES))

    assert chunks[-1] == "data: [DONE]\n\n"
    body = "".join(chunks)
    assert "Result" in body
    assert "http://example.com" in body
    assert "web" in body


# --- Test 4: providers fail -> hybrid_search used as fallback ---------------

def test_providers_fail_then_hybrid_search_chat_fallback():
    hybrid = MockHybridSearch()
    failing = FakeProvider(available=True, chat_side_effect=ConnectionError("down"))
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=(failing,))
        result = r.chat(_MESSAGES)

    assert "error" not in result
    content = result["choices"][0]["message"]["content"]
    assert "Result" in content


def test_providers_fail_then_hybrid_search_stream_fallback():
    hybrid = MockHybridSearch()
    failing = FakeProvider(available=True, stream_side_effect=ConnectionError("down"))
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=(failing,))
        chunks = list(r.stream(_MESSAGES))

    assert chunks[-1] == "data: [DONE]\n\n"
    body = "".join(chunks)
    assert "Result" in body


# --- Test 5: extract user query (last user message) -------------------------

def test_extracts_last_user_message_as_query():
    hybrid = MockHybridSearch()
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=())
        messages = [
            {"role": "system", "content": "system prompt"},
            {"role": "user", "content": "first question"},
            {"role": "assistant", "content": "first answer"},
            {"role": "user", "content": "last user question"},
        ]
        r.chat(messages)
    assert hybrid.calls[-1][0] == "last user question"


# --- Test 6: hybrid_search error -> fall back to 503 stub, don't crash -----

def test_hybrid_search_error_returns_503_stub_chat():
    hybrid = MockHybridSearch(error=RuntimeError("index down"))
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=())
        result = r.chat(_MESSAGES)
    assert "error" in result
    assert result["error"]["code"] == "provider_outage"


def test_hybrid_search_error_streams_error_then_done():
    hybrid = MockHybridSearch(error=RuntimeError("index down"))
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=())
        chunks = list(r.stream(_MESSAGES))  # must not raise

    assert chunks[-1] == "data: [DONE]\n\n"
    body = "".join(chunks)
    assert "[DONE]" in body


# --- Test 7: empty user message short-circuits to 503 ----------------------

def test_empty_user_message_returns_503_chat():
    hybrid = MockHybridSearch()
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=())
        result = r.chat([{"role": "system", "content": "system only"}])
    assert "error" in result
    assert result["error"]["code"] == "provider_outage"
    assert hybrid.calls == []  # no search performed


def test_empty_user_message_returns_503_stream():
    hybrid = MockHybridSearch()
    with _mock_create_hybrid_search(hybrid):
        r = _make_router(providers=())
        chunks = list(r.stream([{"role": "system", "content": "system only"}]))
    assert chunks[-1] == "data: [DONE]\n\n"
    assert hybrid.calls == []  # no search performed
