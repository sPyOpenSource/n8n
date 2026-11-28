"""Mock external WebSocket server for end-to-end testing.

Speaks the push/pull protocol expected by WebSocketTransport:

Client → server:
  {"id": "...", "type": "chat", "conversation_id": null,
   "request": {"model": "copilot", "messages": [...], "tools": null,
               "tool_choice": null, "stream": false}}
  {"id": "...", "type": "stream", "conversation_id": null,
   "request": {"model": "copilot", "messages": [...], "tools": null,
               "tool_choice": null, "stream": true}}
  {"id": "...", "type": "cancel"}

Server → client:
  {"id": "...", "type": "result", "data": <chat.completion>}
  {"id": "...", "type": "chunk", "data": <chat.completion.chunk>}
  {"id": "...", "type": "done"}
  {"id": "...", "type": "error", "error": {"message": "...", "type": "...", "code": "..."}}
"""

import asyncio
import json
import logging
import uuid

import websockets

log = logging.getLogger(__name__)


class MockWebSocketServer:
    """In-process mock server speaking the push/pull protocol."""

    def __init__(self, host="127.0.0.1", port=8765):
        self.host = host
        self.port = port
        self._server = None
        self._responses = {}  # request_id -> list of response frames

    async def _handler(self, websocket):
        async for message in websocket:
            try:
                frame = json.loads(message)
            except (TypeError, ValueError):
                log.warning("Ignoring malformed frame from client")
                continue
            request_id = frame.get("id")
            frame_type = frame.get("type")

            if frame_type == "cancel":
                # Client cancelled; stop producing for this request.
                self._responses.pop(request_id, None)
                continue

            if frame_type not in ("chat", "stream"):
                continue

            request = frame.get("request", {})
            messages = request.get("messages", [])
            last_user = ""
            for m in reversed(messages):
                if m.get("role") == "user":
                    last_user = m.get("content", "")
                    break

            if frame_type == "chat":
                await websocket.send(json.dumps({
                    "id": request_id,
                    "type": "result",
                    "data": {
                        "id": f"chatcmpl-mock-{uuid.uuid4().hex[:8]}",
                        "object": "chat.completion",
                        "created": 0,
                        "model": request.get("model", "copilot"),
                        "choices": [{
                            "index": 0,
                            "message": {"role": "assistant",
                                        "content": f"mock reply to: {last_user}"},
                            "finish_reason": "stop",
                        }],
                    },
                }))
            elif frame_type == "stream":
                reply = f"mock stream reply to: {last_user}"
                words = reply.split()
                for i, word in enumerate(words):
                    await websocket.send(json.dumps({
                        "id": request_id,
                        "type": "chunk",
                        "data": {
                            "id": f"chatcmpl-mock-{uuid.uuid4().hex[:8]}",
                            "object": "chat.completion.chunk",
                            "created": 0,
                            "model": request.get("model", "copilot"),
                            "choices": [{"index": 0,
                                         "delta": {"content": word + " "},
                                         "finish_reason": None}],
                        },
                    }))
                    await asyncio.sleep(0.01)
                await websocket.send(json.dumps({"id": request_id, "type": "done"}))

    def start(self):
        """Start the mock server in a background thread."""
        import threading
        import time

        def run():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            async def _start():
                self._server = await websockets.serve(self._handler, self.host, self.port)

            loop.run_until_complete(_start())
            loop.run_forever()

        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()
        # Give the server a moment to start listening.
        time.sleep(0.5)

    def stop(self):
        """Stop the mock server."""
        if self._server:
            self._server.close()
            try:
                loop = asyncio.new_event_loop()
                loop.run_until_complete(self._server.wait_closed())
                loop.close()
            except Exception:
                pass
        self._thread.join(timeout=2)


if __name__ == "__main__":
    import signal
    import sys

    server = MockWebSocketServer()
    server.start()
    print(f"Mock WebSocket server on ws://{server.host}:{server.port}")
    print("Press Ctrl+C to stop")
    try:
        while True:
            signal.pause()
    except KeyboardInterrupt:
        server.stop()
        print("\nStopped.")
