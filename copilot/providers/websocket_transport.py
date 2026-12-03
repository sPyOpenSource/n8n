"""WebSocket transport — persistent bidirectional push/pull protocol.

This is the router's transport, not an AbstractProvider. It owns one
persistent WebSocket connection to an external server and carries chat/stream
requests with UUID request-ID correlation so concurrent requests share the
socket without mixing responses.
"""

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

log = logging.getLogger(__name__)


class WebSocketTransport:
    """Provider backed by one persistent WebSocket connection.

    Requests carry UUIDs. A reader thread dispatches pushed frames to the
    queue registered for that UUID, so concurrent callers share the socket
    without mixing responses.
    """

    label = "WebSocket"
    default_model = "copilot"
    needs_auth = False

    def __init__(self):
        self._url = str(os.environ.get("WEBSOCKET_URL") or config.get("WEBSOCKET_URL") or "").strip()
        self._timeout = float(os.environ.get("WEBSOCKET_TIMEOUT") or config.get("WEBSOCKET_TIMEOUT") or 60)
        models = os.environ.get("WEBSOCKET_MODELS") or config.get("WEBSOCKET_MODELS") or "copilot"
        self._models = [name.strip() for name in str(models).split(",") if name.strip()]
        self._ws = None
        self._reader = None
        self._pending: dict[str, queue.Queue] = {}
        self._write_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._closed = False
        log.info(
            "WebSocketTransport initialized: url=%s, models=%s, timeout=%s",
            self._url,
            self._models,
            self._timeout,
        )

    def is_available(self) -> bool:
        """Return True if a WebSocket URL is configured and not closed.

        Does not attempt to connect — connection is lazy on first request.
        """
        return bool(self._url) and not self._closed

    def list_models(self) -> list[dict]:
        return [
            {"id": name, "object": "model", "created": 0, "owned_by": "websocket"}
            for name in self._models
        ]

    def _connect(self):
        """Establish a WebSocket connection (lazy, idempotent)."""
        with self._state_lock:
            if self._closed:
                raise ProviderError("WebSocket transport is closed")
            if self._ws is not None:
                return self._ws
            if not self._url.startswith(("ws://", "wss://")):
                raise ProviderError(f"Invalid WEBSOCKET_URL scheme: {self._url!r}")
            log.info("WebSocket connecting to %s", self._url)
        try:
            ws = websocket.create_connection(self._url, timeout=self._timeout)
        except Exception as exc:
            log.warning("WebSocket connection failed: %s", exc)
            raise ProviderError(f"WebSocket connection failed: {exc}") from exc
        log.info("WebSocket connected to %s", self._url)
        with self._state_lock:
            if self._closed or self._ws is not None:
                try:
                    ws.close()
                except Exception:
                    pass
                if self._closed:
                    raise ProviderError("WebSocket transport is closed")
                log.info("WebSocket connection superseded by an existing one; closing duplicate")
                return self._ws
            self._ws = ws
            self._reader = threading.Thread(
                target=self._read_loop, args=(ws,), name="ws-transport-reader", daemon=True
            )
            self._reader.start()
            log.info("WebSocket reader thread started")
            return ws

    def _read_loop(self, ws):
        """Reader thread: dispatch pushed frames to pending request queues."""
        reason = "WebSocket reader stopped"
        try:
            while True:
                try:
                    raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue  # idle socket: per-request queue has its own timeout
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
                log.info("WebSocket frame received: id=%s, type=%s", request_id, frame.get("type"))
                with self._state_lock:
                    target = self._pending.get(request_id)
                if target is not None:
                    log.info("WebSocket frame dispatched to request queue: id=%s", request_id)
                    target.put(frame)
        except Exception as exc:
            reason = f"WebSocket reader failed: {exc}"
            log.warning("WebSocket reader failed: %s", exc)
        finally:
            self._drop_connection(ws, reason)

    def _drop_connection(self, ws, reason: str):
        """Drop the connection and fail all pending requests."""
        with self._state_lock:
            if self._ws is ws:
                self._ws = None
                self._reader = None
            pending = list(self._pending.values())
            self._pending.clear()
        log.info(
            "WebSocket connection dropped: reason=%s, pending_requests=%d", reason, len(pending)
        )
        for target in pending:
            target.put({"type": "error", "error": {"message": reason, "type": "connection_error"}})
        try:
            ws.close()
        except Exception:
            pass

    def _send(self, frame: dict, *, connect: bool = True):
        """Send a frame over the WebSocket, optionally connecting first."""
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

    def chat(
        self,
        messages,
        model=None,
        tools=None,
        tool_choice=None,
        conversation_id=None,
    ) -> dict:
        """Send a chat request over the WebSocket and return the completion dict."""
        request_id = uuid.uuid4().hex
        target: queue.Queue = queue.Queue()
        with self._state_lock:
            self._pending[request_id] = target
        try:
            log.info(
                "WebSocket request dispatched: id=%s, type=chat, model=%s",
                request_id,
                model or self.default_model,
            )
            self._send({
                "id": request_id,
                "type": "chat",
                "conversation_id": conversation_id,
                "request": {
                    "model": model or self.default_model,
                    "messages": messages,
                    "tools": tools,
                    "tool_choice": tool_choice,
                    "stream": False,
                },
            })
        except Exception:
            with self._state_lock:
                self._pending.pop(request_id, None)
            raise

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
            with self._state_lock:
                self._pending.pop(request_id, None)

    def stream(
        self,
        messages,
        model=None,
        tools=None,
        tool_choice=None,
        conversation_id=None,
    ) -> Generator[str, None, None]:
        """Stream chat response over WebSocket, yielding SSE-formatted chunks."""
        from server.openai_format import new_id, sse_event, stream_chunk

        request_id = uuid.uuid4().hex
        target: queue.Queue = queue.Queue()
        with self._state_lock:
            self._pending[request_id] = target
        try:
            log.info(
                "WebSocket request dispatched: id=%s, type=stream, model=%s",
                request_id,
                model or self.default_model,
            )
            self._send({
                "id": request_id,
                "type": "stream",
                "conversation_id": conversation_id,
                "request": {
                    "model": model or self.default_model,
                    "messages": messages,
                    "tools": tools,
                    "tool_choice": tool_choice,
                    "stream": True,
                },
            })
        except Exception:
            with self._state_lock:
                self._pending.pop(request_id, None)
            raise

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
                    error = frame.get("error") if isinstance(frame.get("error"), dict) else {}
                    message = str(error.get("message") or "WebSocket stream failed")
                    if emitted:
                        yield sse_event(stream_chunk(
                            new_id(), int(time.time()), model or self.default_model,
                            {"content": f"\n[error: {message}]"}, finish="error"
                        ))
                        finished = True
                    else:
                        raise self._error(frame)
                else:
                    raise ProviderError(f"Unexpected WebSocket stream frame: {kind!r}")
            yield "data: [DONE]\n\n"
        except GeneratorExit:
            # Consumer exited early - send cancel frame
            try:
                self._send({"id": request_id, "type": "cancel"}, connect=False)
            except ProviderError:
                pass
            raise
        finally:
            with self._state_lock:
                self._pending.pop(request_id, None)

    def _error(self, frame: dict):
        """Convert a WebSocket error frame to a provider exception."""
        error = frame.get("error") if isinstance(frame.get("error"), dict) else {}
        message = str(error.get("message") or "WebSocket request failed")
        code = str(error.get("code") or error.get("type") or "").lower()
        if "429" in code or "rate_limit" in code:
            return ResourceExhausted(message)
        return ProviderError(message)

    def close(self):
        """Close the WebSocket connection and fail all pending requests."""
        log.info("WebSocket transport closing")
        with self._state_lock:
            self._closed = True
        ws = self._ws
        if ws is not None:
            self._drop_connection(ws, "WebSocket transport closed")
