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

    def __init__(self, router=None):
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
        self.router = router
        log.info(
            "WebSocketTransport initialized: url=%s, models=%s, timeout=%s",
            self._url,
            self._models,
            self._timeout,
        )

    def is_available(self) -> bool:
        if not (bool(self._url) and not self._closed):
            return False
        try:
            self._connect()
            self._send({"models": self._models, "type": "llm"})
        except Exception as exc:  # noqa: BLE001 — connection failures should not crash the server
            log.warning("WebSocket transport not available: %s", exc)
            return False
        return bool(self._url) and not self._closed

    def list_models(self) -> list[dict]:
        return [
            {"id": name, "object": "model", "created": 0, "owned_by": "websocket"}
            for name in self._models
        ]

    def _connect(self):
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
                    result = self.router.chat(raw)
                    self._send({"type": "ack", "data": result}, connect=False)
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
            log.info(
                "WebSocket request dispatched: id=%s, type=%s, model=%s",
                request_id,
                frame_type,
                request.get("model"),
            )
            result = self.router.chat(frame_type)
            self._send({
                "id": request_id,
                "type": "result",
                "conversation_id": conversation_id,
                "data": result
            })
        except Exception:
            with self._state_lock:
                self._pending.pop(request_id, None)
            raise
        return request_id, target

    def _forget(self, request_id: str):
        with self._state_lock:
            self._pending.pop(request_id, None)
        log.info("WebSocket request cleaned up: id=%s", request_id)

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

    def close(self):
        log.info("WebSocket transport closing")
        with self._state_lock:
            self._closed = True
        ws = self._ws
        if ws is not None:
            self._drop_connection(ws, "WebSocket transport closed")
