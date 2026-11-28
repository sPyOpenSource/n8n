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
        self._closed = False
        log.debug(
            "WebSocketProvider initialized: url=%s, models=%s, timeout=%s",
            self._url,
            self._models,
            self._timeout,
        )

    def is_available(self) -> bool:
        return bool(self._url) and not self._closed

    def list_models(self) -> list[dict]:
        return [
            {"id": name, "object": "model", "created": 0, "owned_by": "websocket"}
            for name in self._models
        ]

    def _connect(self):
        with self._state_lock:
            if self._closed:
                raise ProviderError("WebSocket provider is closed")
            if self._ws is not None:
                return self._ws
            if not self.is_available():
                raise ProviderError("WEBSOCKET_URL is not configured")
            if not self._url.startswith(("ws://", "wss://")):
                raise ProviderError(f"Invalid WEBSOCKET_URL scheme: {self._url!r}")
            headers = [f"Authorization: Bearer {self._api_key}"] if self._api_key else None
            log.debug("WebSocket connecting to %s", self._url)
        try:
            ws = websocket.create_connection(self._url, header=headers, timeout=self._timeout)
        except Exception as exc:
            log.warning("WebSocket connection failed: %s", exc)
            raise ProviderError(f"WebSocket connection failed: {exc}") from exc
        log.debug("WebSocket connected to %s", self._url)
        with self._state_lock:
            if self._closed or self._ws is not None:
                try:
                    ws.close()
                except Exception:
                    pass
                if self._closed:
                    raise ProviderError("WebSocket provider is closed")
                log.debug("WebSocket connection superseded by an existing one; closing duplicate")
                return self._ws
            self._ws = ws
            self._reader = threading.Thread(
                target=self._read_loop, args=(ws,), name="ws-provider-reader", daemon=True
            )
            self._reader.start()
            log.debug("WebSocket reader thread started")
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
                log.debug("WebSocket frame received: id=%s, type=%s", request_id, frame.get("type"))
                with self._state_lock:
                    target = self._pending.get(request_id)
                if target is not None:
                    log.debug("WebSocket frame dispatched to request queue: id=%s", request_id)
                    target.put(frame)
        except Exception as exc:
            reason = f"WebSocket reader failed: {exc}"
            log.warning("WebSocket reader failed: %s", exc)
        finally:
            self._drop_connection(ws, reason)

    def _drop_connection(self, ws, reason: str):
        with self._state_lock:
            if self._ws is ws:
                self._ws = None
                self._reader = None
            pending = list(self._pending.values())
            self._pending.clear()
        log.debug(
            "WebSocket connection dropped: reason=%s, pending_requests=%d", reason, len(pending)
        )
        for target in pending:
            target.put({"type": "error", "error": {"message": reason, "type": "connection_error"}})
        try:
            ws.close()
        except Exception:
            pass

    def _send(self, frame: dict, *, connect: bool = True):
        if connect:
            ws = self._connect()
        else:
            with self._state_lock:
                ws = self._ws
            if ws is None:
                return
        try:
            with self._write_lock:
                ws.send(json.dumps(frame))
        except Exception as exc:
            self._drop_connection(ws, f"WebSocket send failed: {exc}")
            if connect:
                raise ProviderError(f"WebSocket send failed: {exc}") from exc

    def _start(self, frame_type: str, request: dict, conversation_id):
        request_id = uuid.uuid4().hex
        target: queue.Queue = queue.Queue()
        with self._state_lock:
            self._pending[request_id] = target
        try:
            log.debug(
                "WebSocket request dispatched: id=%s, type=%s, model=%s",
                request_id,
                frame_type,
                request.get("model"),
            )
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
        log.debug("WebSocket request cleaned up: id=%s", request_id)

    def _cancel(self, request_id: str):
        try:
            self._send({"id": request_id, "type": "cancel"}, connect=False)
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
            log.debug(
                "WebSocket chat request completed: id=%s, choices=%d",
                request_id,
                len(frame["data"].get("choices", [])),
            )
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
        chunk_count = 0
        try:
            while not finished:
                try:
                    frame = target.get(timeout=self._timeout)
                except queue.Empty as exc:
                    raise ProviderError("WebSocket stream request timed out") from exc
                kind = frame.get("type")
                if kind == "chunk" and isinstance(frame.get("data"), dict):
                    emitted = True
                    chunk_count += 1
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
            log.debug(
                "WebSocket stream request completed: id=%s, chunks=%d",
                request_id,
                chunk_count,
            )
            yield "data: [DONE]\n\n"
        finally:
            self._forget(request_id)
            if not finished:
                log.debug("WebSocket stream cancelled early: id=%s", request_id)
                self._cancel(request_id)

    def close(self):
        log.debug("WebSocket provider closing")
        with self._state_lock:
            self._closed = True
        ws = self._ws
        if ws is not None:
            self._drop_connection(ws, "WebSocket provider closed")
