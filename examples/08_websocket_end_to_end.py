"""End-to-end WebSocket transport demo.

Starts a mock external WebSocket server, configures the local router to route
all chat/stream requests through the WebSocket transport, and demonstrates
chat() and stream() working end-to-end over the persistent WebSocket connection.

Run:

    python examples/08_websocket_end_to_end.py

This uses the mock server (examples/07_websocket_mock_server.py), so no real
LLM or API key is needed.
"""

import os
import sys
import importlib

# Ensure the repo root is on sys.path when run directly.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

mock_server_mod = importlib.import_module("examples.07_websocket_mock_server")
MockWebSocketServer = mock_server_mod.MockWebSocketServer
from server.api import build_router

_MESSAGES = [{"role": "user", "content": "Tell me a short joke"}]


def main():
    # Start the mock external WebSocket server.
    mock = MockWebSocketServer(port=8765)
    mock.start()

    try:
        os.environ["WEBSOCKET_URL"] = "ws://127.0.0.1:8765"
        os.environ["WEBSOCKET_MODELS"] = "copilot"
        os.environ["WEBSOCKET_TIMEOUT"] = "30"

        # Build the router with the WebSocket transport.
        router = build_router()

        # Verify the transport is active.
        transport = router._websocket_transport
        if transport is None or not transport.is_available():
            print("ERROR: WebSocket transport is not available")
            return 1
        print(f"WebSocket transport active: {transport._url}")
        print(f"Models: {[m['id'] for m in transport.list_models()]}")
        print()

        # Non-streaming chat through the transport.
        print("=== chat() ===")
        result = router.chat(_MESSAGES)
        print(result["choices"][0]["message"]["content"])
        print()

        # Streaming chat through the transport.
        print("=== stream() ===")
        for chunk in router.stream(_MESSAGES):
            print(chunk, end="", flush=True)
        print()
        print()

        print("End-to-end WebSocket transport demo complete.")
        return 0

    finally:
        mock.stop()


if __name__ == "__main__":
    sys.exit(main())
