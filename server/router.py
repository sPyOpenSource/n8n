"""Router — dispatches requests across a provider pool with failover."""

import asyncio
import json as _json
import logging
import time as _time
from typing import Any

import httpx

from copilot.driver import ProviderError, ResourceExhausted
from copilot.providers.base import AbstractProvider

from .health_watcher import HealthWatcher
from .score_keeper import ScoreKeeper
from .selector import ProviderSelector

try:
    from hybrid_search import create_hybrid_search
except ImportError:
    create_hybrid_search = None

log = logging.getLogger(__name__)


def stream_with_usage(provider: AbstractProvider, messages, tools, tool_choice, conversation_id, token_tracker):
    usage_recorded = False
    for chunk in provider.stream(messages, tools=tools, tool_choice=tool_choice, conversation_id=conversation_id):
        yield chunk
        if not usage_recorded and token_tracker:
            if isinstance(chunk, dict) and "usage" in chunk:
                u = chunk["usage"]
                token_tracker.record_usage(provider.label, u.get("prompt_tokens", 0), u.get("completion_tokens", 0))
                usage_recorded = True
            elif isinstance(chunk, str) and chunk.startswith("data: "):
                try:
                    data_str = chunk[6:].strip()
                    if data_str != "[DONE]":
                        data = _json.loads(data_str)
                        if isinstance(data, dict) and "usage" in data:
                            u = data["usage"]
                            token_tracker.record_usage(provider.label, u.get("prompt_tokens", 0), u.get("completion_tokens", 0))
                            usage_recorded = True
                        else:
                            token_tracker.record_usage(provider.label, len(chunk), 0)
                            usage_recorded = True
                except Exception:
                    pass


class Router:
    """Scoring-based router with dynamic failover and 503 stub on total outage.

    Supports two modes:

    *Failsafe.* When ``model_config`` is non-empty, uses scoring, health
    watching, and provider-specific model mapping. Model aliases and
    provider priorities come from the config.

    *Legacy.* When ``model_config`` is empty, falls back to a simple
    priority-ordered dispatch (like the old ``Router``). Create it with
    ``Router.from_priority_list(providers, token_tracker=...)``.

    When ``websocket_transport`` is provided and available, chat and stream
    requests are routed through the WebSocket transport instead of the
    provider pool; the provider pool is used as a fallback when the
    transport is unavailable or fails.
    """

    def __init__(
        self,
        providers: dict[str, AbstractProvider],
        score_keeper: ScoreKeeper,
        selector: ProviderSelector,
        health_watcher: HealthWatcher,
        token_tracker: Any = None,
        websocket_transport: Any = None,
        hybrid_search_backend: str | None = None,
        hybrid_search_db_path: str | None = None,
    ):
        self._providers = providers
        self._score_keeper = score_keeper
        self._selector = selector
        self._health_watcher = health_watcher
        self._token_tracker = token_tracker
        self._websocket_transport = websocket_transport
        self._hybrid_search_backend = hybrid_search_backend
        self._hybrid_search_db_path = hybrid_search_db_path

    @classmethod
    def from_priority_list(
        cls,
        providers: list[AbstractProvider],
        token_tracker: Any = None,
        websocket_transport: Any = None,
        hybrid_search_backend: str | None = None,
        hybrid_search_db_path: str | None = None,
    ) -> "Router":
        """Build a legacy-style router from a simple provider list.

        Internally creates empty scoring/health/select/config plumbing.
        Uses provider labels as names for dict-based dispatch.
        """

        sk = ScoreKeeper()
        sel = ProviderSelector()
        hw = HealthWatcher()

        prov_dict = {p.label: p for p in providers}
        return cls(
            providers=prov_dict,
            score_keeper=sk,
            selector=sel,
            health_watcher=hw,
            token_tracker=token_tracker,
            websocket_transport=websocket_transport,
            hybrid_search_backend=hybrid_search_backend,
            hybrid_search_db_path=hybrid_search_db_path,
        )

    def _available_candidates(self, exclude: set[str]) -> dict[str, AbstractProvider]:
        candidates = {}
        for name in self._providers:
            if name in exclude:
                continue
            prov = self._providers.get(name)
            if prov and prov.is_available() and self._health_watcher.status(name) != HealthWatcher.STATUS_UNHEALTHY:
                candidates[name] = prov
        return candidates

    def list_models(self) -> list[dict]:
        models = []
        if self._websocket_transport is not None and self._websocket_transport.is_available():
            models.extend(self._websocket_transport.list_models())
        return models

    def _extract_user_query(self, messages: list[dict[str, Any]]) -> str:
        """Return the content of the last user message, or ``""`` if none."""
        for message in reversed(messages or []):
            if isinstance(message, dict) and message.get("role") == "user":
                content = message.get("content") or ""
                return content if isinstance(content, str) else str(content)
        return ""

    def _run_hybrid_search_sync(self, query: str) -> list:
        """Run the async ``hybrid_search.search()`` from this sync context.

        Creates a fresh :class:`hybrid_search.HybridSearch` instance for each
        call so its ``httpx.AsyncClient`` is bound to the same event loop that
        runs the search. This avoids the ``Event loop is closed`` error that
        occurs when a long-lived client created in one ``asyncio.run()`` call is
        reused in a subsequent one.

        Uses ``asyncio.run`` which creates a fresh event loop on the current
        thread. This is safe from both plain sync threads and executor threads
        (the only contexts where :meth:`chat` / :meth:`stream` are invoked).
        """
        if create_hybrid_search is None:
            return []
        if not self._hybrid_search_backend:
            return []

        async def _run():
            hs = await create_hybrid_search(
                backend=self._hybrid_search_backend,
                db_path=self._hybrid_search_db_path,
            )
            try:
                return await hs.search(query)
            finally:
                await hs.close()

        return asyncio.run(_run())

    @staticmethod
    def _format_hybrid_results(results: list) -> str:
        """Format hybrid search results as plain text for an assistant reply."""
        results = results or []
        if not results:
            return "Hybrid search: no results found."
        lines = ["Hybrid search results:"]
        for index, result in enumerate(results, start=1):
            if isinstance(result, dict):
                title = result.get("title", "")
                url = result.get("url", "")
                snippet = result.get("snippet", "")
                source = result.get("source", "web")
            else:
                title = getattr(result, "title", "")
                url = getattr(result, "url", "")
                snippet = getattr(result, "snippet", "")
                source = getattr(result, "source", "web")
            lines.append(f"{index}. [{source}] {title}")
            if url:
                lines.append(f"   URL: {url}")
            if snippet:
                lines.append(f"   Snippet: {snippet}")
        return "\n".join(lines)

    def _hybrid_search_chat(
        self,
        messages: list[dict[str, Any]],
        conversation_id: str | None = None,
    ) -> dict:
        """Build a chat completion from hybrid search results (all-provider outage fallback)."""
        from .openai_format import completion_response

        try:
            query = self._extract_user_query(messages)
            if not query:
                return self._503_stub("no user message to search for")
            results = self._run_hybrid_search_sync(query)
            text = self._format_hybrid_results(results)
            return completion_response(
                text, model="hybrid-search", conversation_id=conversation_id
            )
        except Exception as exc:  # noqa: BLE001 - never crash on a fallback path
            log.warning("Hybrid search chat fallback failed: %s", exc)
            return self._503_stub("hybrid search unavailable")

    def _hybrid_search_stream(
        self,
        messages: list[dict[str, Any]],
        conversation_id: str | None = None,
    ):
        """Yield SSE chunks with hybrid search results, then [DONE] (all-provider outage fallback)."""
        from .openai_format import sse_event, stream_chunk, new_id

        try:
            query = self._extract_user_query(messages)
            if not query:
                yield from self._error_sse(
                    "hybrid-search", "error: no user message to search for"
                )
                return
            results = self._run_hybrid_search_sync(query)
            text = self._format_hybrid_results(results)
            cid = new_id()
            created = int(_time.time())
            yield sse_event(stream_chunk(cid, created, "hybrid-search", {"content": text}))
            yield "data: [DONE]\n\n"
        except Exception as exc:  # noqa: BLE001 - never crash on a fallback path
            log.warning("Hybrid search stream fallback failed: %s", exc)
            yield from self._error_sse("hybrid-search", f"error: hybrid search unavailable: {exc}")
            yield "data: [DONE]\n\n"

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str | dict[str, Any] | None = None,
        conversation_id: str | None = None,
    ) -> dict:
        # Route through WebSocket transport when available (router transport),
        # falling back to the provider pool on failure.
        if self._websocket_transport is not None and self._websocket_transport.is_available():
            try:
                return self._websocket_transport.chat(
                    messages, tools=tools, tool_choice=tool_choice,
                    conversation_id=conversation_id,
                )
            except (ConnectionError, TimeoutError, ResourceExhausted, ProviderError, httpx.HTTPStatusError) as exc:
                log.warning("WebSocket transport failed: %s; falling back to providers", exc)

        tried: set[str] = set()
        while True:
            candidates = self._available_candidates(tried)
            if not candidates:
                if self._hybrid_search_backend is not None:
                    return self._hybrid_search_chat(messages, conversation_id)
                return self._503_stub("all providers unavailable")

            signals = {name: self._score_keeper.scores(name) for name in candidates}
            chosen = self._selector.select(signals, exclude=tried)
            if chosen is None:
                if self._hybrid_search_backend is not None:
                    return self._hybrid_search_chat(messages, conversation_id)
                return self._503_stub("all providers unavailable")

            provider = self._providers[chosen]
            start = _time.monotonic()
            try:
                result = provider.chat(messages, tools=tools, tool_choice=tool_choice, conversation_id=conversation_id)
                elapsed = (_time.monotonic() - start) * 1000
                self._score_keeper.record_success(chosen, elapsed)
                self._health_watcher.record_success(chosen)
                if self._token_tracker and isinstance(result, dict) and "usage" in result:
                    u = result["usage"]
                    self._token_tracker.record_usage(provider.label, u.get("prompt_tokens", 0), u.get("completion_tokens", 0))
                return result
            except (ConnectionError, TimeoutError, ResourceExhausted, ProviderError, httpx.HTTPStatusError) as exc:
                log.warning("Provider %s failed: %s; trying next", chosen, exc)
                self._score_keeper.record_error(chosen)
                self._health_watcher.record_failure(chosen, str(exc))
                tried.add(chosen)
                continue

    def _error_sse(self, model: str, message: str):
        from .openai_format import sse_event, stream_chunk, new_id
        cid = new_id()
        created = int(_time.time())
        yield sse_event(stream_chunk(cid, created, model, {"content": f"\n[{message}]"}, finish="error"))
        yield "data: [DONE]\n\n"

    def stream(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str | dict[str, Any] | None = None,
        conversation_id: str | None = None,
    ):
        # Route through WebSocket transport when available (router transport),
        # falling back to the provider pool on failure.
        if self._websocket_transport is not None and self._websocket_transport.is_available():
            try:
                yield from self._websocket_transport.stream(
                    messages, tools=tools, tool_choice=tool_choice,
                    conversation_id=conversation_id,
                )
                return
            except (ConnectionError, TimeoutError, ResourceExhausted, ProviderError, httpx.HTTPStatusError) as exc:
                log.warning("WebSocket transport stream failed: %s; falling back to providers", exc)
                yield from self._error_sse("copilot", f"error: transport failed: {exc}")
                return

        tried: set[str] = set()
        while True:
            candidates = self._available_candidates(tried)
            if not candidates:
                if self._hybrid_search_backend is not None:
                    yield from self._hybrid_search_stream(messages, conversation_id)
                else:
                    yield from self._error_sse("copilot", "error: all providers unavailable")
                return

            signals = {name: self._score_keeper.scores(name) for name in candidates}
            chosen = self._selector.select(signals, exclude=tried)
            if chosen is None:
                if self._hybrid_search_backend is not None:
                    yield from self._hybrid_search_stream(messages, conversation_id)
                else:
                    yield from self._error_sse("copilot", "error: all providers unavailable")
                return

            provider = self._providers[chosen]
            try:
                start = _time.monotonic()
                yield from stream_with_usage(provider, messages, tools, tool_choice, conversation_id, self._token_tracker)
                elapsed = (_time.monotonic() - start) * 1000
                self._score_keeper.record_success(chosen, elapsed)
                self._health_watcher.record_success(chosen)
                return
            except (ConnectionError, TimeoutError, ResourceExhausted, ProviderError, httpx.HTTPStatusError) as exc:
                log.warning("Provider %s stream failed: %s; trying next", chosen, exc)
                self._score_keeper.record_error(chosen)
                self._health_watcher.record_failure(chosen, str(exc))
                tried.add(chosen)
                continue

    def _503_stub(self, reason: str) -> dict:
        return {
            "error": {
                "message": "Service temporarily unavailable, please retry",
                "type": "insufficient_capacity",
                "code": "provider_outage",
            }
        }
    