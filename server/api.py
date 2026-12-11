"""FastAPI app wiring multiple providers onto the OpenAI Chat Completions API."""

import logging
import json
import asyncio

from fastapi import FastAPI, Body, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse

from copilot.driver import ClearanceRequired
from copilot.providers.copilot_provider import CopilotProvider
from copilot.providers.ollama_provider import OllamaProvider
from copilot.providers.openai_provider import OpenAIProvider
from copilot.providers.openrouter_provider import OpenRouterProvider
from copilot.providers.google_provider import GoogleProvider
from copilot.providers.nvidia_provider import NvidiaProvider
from copilot.providers.opencode_zen_provider import OpencodeZenProvider
from copilot.providers.websocket_transport import WebSocketTransport

from .config import config
from .openai_format import new_id, sse_event, stream_chunk
from .prompt import trim_messages, compress_messages
from .ratelimit import TokenBucket
from .router import Router
from .schemas import ChatCompletionRequest
from .token_tracker import TokenTracker

try:
    from hybrid_search import create_hybrid_search
except ImportError:
    create_hybrid_search = None

app = FastAPI(title="Copilot OpenAI-compatible API", version="1.0.0")

log = logging.getLogger(__name__)


def build_router() -> Router:
    """Instantiate providers from config and return a Router.

    When WEBSOCKET_URL is configured, a WebSocketTransport is created as the
    router's transport: all chat/stream requests route through the persistent
    WebSocket connection to an external server, with the provider pool as
    fallback on transport failure.
    """
    registry = {
        "copilot": lambda: CopilotProvider(interactive_clear=False, headless_clear=False),
        "ollama": lambda: OllamaProvider(),
        "openai": lambda: OpenAIProvider(),
        "openrouter": lambda: OpenRouterProvider(),
        "google": lambda: GoogleProvider(),
        "nvidia": lambda: NvidiaProvider(),
        "opencode_zen": lambda: OpencodeZenProvider(),
    }

    providers = []
    priority = config.get("PROVIDER_PRIORITY").split(",")
    for name in [p.strip() for p in priority]:
        factory = registry.get(name)
        if factory is None:
            log.warning("Unknown provider %r in PROVIDER_PRIORITY; skipping", name)
            continue
        try:
            p = factory()
            if p.is_available():
                providers.append(p)
                log.info("Provider %s: available (%d models)", p.label, len(p.list_models()))
            else:
                log.info("Provider %s: not available (skipping)", p.label)
        except Exception as exc:
            log.warning("Provider %s failed to initialize: %s; skipping", name, exc)

    # Hybrid search fallback (used when all providers are unavailable).
    hybrid_search_backend = None
    hybrid_search_db_path = None
    if create_hybrid_search is not None and config.get("HYBRID_SEARCH_ENABLED"):
        hybrid_search_backend = config.get("HYBRID_SEARCH_BACKEND")
        hybrid_search_db_path = config.get("HYBRID_SEARCH_DB_PATH")
        log.info(
            "Hybrid search fallback: available (backend=%s)",
            hybrid_search_backend,
        )
    test = Router.from_priority_list(
        providers,
        token_tracker=token_tracker,
        hybrid_search_backend=hybrid_search_backend,
        hybrid_search_db_path=hybrid_search_db_path,
    )
    # WebSocket transport as router transport (not a provider in the pool).
    websocket_transport = None
    if config.get("WEBSOCKET_URL"):
        websocket_transport = WebSocketTransport(test)
        if websocket_transport.is_available():
            log.info(
                "WebSocket transport: available (%d models)",
                len(websocket_transport.list_models()),
            )
        else:
            log.info("WebSocket transport: not available (skipping)")
            websocket_transport = None

    return test


# Global state
token_tracker = TokenTracker()
router = build_router()
rate_limiter = TokenBucket(config.get("RATE_LIMIT_RPM"), config.get("RATE_LIMIT_BURST"))

def reload_server_state():
    """Update router and rate limiter when config changes."""
    global router
    log.info("Updating server state from new configuration...")
    router = build_router()
    rate_limiter.update_limits(config.get("RATE_LIMIT_RPM"), config.get("RATE_LIMIT_BURST"))

config.on_reload(reload_server_state)

_CLEARANCE_HELP = (
    "Cloudflare clearance expired and could not be refreshed headlessly. "
    "Re-clear in a browser: run `python -m copilot login` (or `python tests/diagnostic.py`) "
    "and pass the 'verify you're human' check, then retry."
)


def rate_limited_response():
    allowed, wait = rate_limiter.try_acquire()
    if allowed:
        return None
    secs = max(1, round(wait))
    rpm = config.get("RATE_LIMIT_RPM")
    return JSONResponse(
        status_code=429,
        headers={"Retry-After": str(secs)},
        content={"error": {
            "message": f"Rate limit exceeded (>{rpm:g} req/min). Retry in {secs}s.",
            "type": "rate_limit_error",
            "code": "rate_limit_exceeded",
        }},
    )


def stream(messages: list, conversation_id=None, tools=None, tool_choice=None):
    cid = new_id()
    created = int(__import__("time").time())
    try:
        yield from router.stream(messages, tools=tools, tool_choice=tool_choice, conversation_id=conversation_id)
    except ClearanceRequired:
        yield sse_event(
            stream_chunk(cid, created, "copilot", {"content": f"\n[error: {_CLEARANCE_HELP}]"}, finish="error")
        )
    except Exception as exc:
        yield sse_event(
            stream_chunk(cid, created, "copilot", {"content": f"\n[error: {exc}]"}, finish="error")
        )


@app.get("/v1/models")
def list_models():
    return {"object": "list", "data": router.list_models()}


@app.get("/v1/models/{model_id:path}")
def get_model_id(model_id: str):
    return {"id": model_id, "object": "model", "created": 0, "owned_by": "unknown"}


@app.get("/api/v1/models")
def list_api_models():
    return {"object": "list", "data": router.list_models()}


@app.get("/v1/probs")
def get_problems():
    return {"problems": []}


@app.post("/api/show")
def post_show():
    return {"show": []}


@app.get("/models")
def get_models():
    return {"object": "list", "data": router.list_models()}


@app.post("/v1/chat/completions")
def chat_completions(req: ChatCompletionRequest):
    # Convert typed request models to plain dicts for downstream providers
    messages = [m.model_dump(exclude_none=True) for m in req.messages]
    #print("Received chat request:", messages)
    max_msgs = config.get("MAX_MESSAGES") or 25
    messages = trim_messages(messages, max_messages=max_msgs)
    if config.get("COMPRESS_ENABLED"):
        before = len(messages)
        messages = compress_messages(
            messages,
            max_chars=config.get("COMPRESS_MAX_CHARS"),
            relevance_threshold=config.get("COMPRESS_RELEVANCE_THRESHOLD"),
            min_keep=config.get("COMPRESS_MIN_KEEP"),
            dedup_threshold=config.get("COMPRESS_DEDUP_THRESHOLD"),
        )
        after = len(messages)
        if before != after:
            log.info("[compress] %d messages → %d (%d%% reduction)",
                     before, after, round((1 - after / before) * 100) if before else 0)
    tools = [t.model_dump(exclude_none=True) for t in req.tools] if req.tools else None
    tool_choice = req.tool_choice

    # Quick sanity — at least one message should have text content
    has_text = any(
        isinstance(m.get("content"), str) and m["content"].strip()
        for m in messages
    )
    if not has_text:
        return JSONResponse(
            status_code=400,
            content={"error": {"message": "no text content in messages", "type": "invalid_request_error"}},
        )
    #print(f"Chat messages={messages}, tools={len(tools) if tools else 0}, tool_choice={tool_choice}")
    limited = rate_limited_response()
    if limited is not None:
        return limited

    if req.stream:
        return StreamingResponse(
            stream(messages, req.conversation_id, tools=tools, tool_choice=tool_choice),
            media_type="text/event-stream",
        )

    try:
        result = router.chat(messages, tools=tools, tool_choice=tool_choice, conversation_id=req.conversation_id)
    except ClearanceRequired:
        return JSONResponse(
            status_code=503,
            content={"error": {"message": _CLEARANCE_HELP, "type": "clearance_required"}},
        )
    except Exception as exc:
        return JSONResponse(
            status_code=502,
            content={"error": {"message": str(exc), "type": "upstream_error"}},
        )
    return result


@app.websocket("/v1/chat/completions")
async def websocket_chat(websocket: WebSocket):
    """WebSocket endpoint for chat completions using the push/pull protocol.

    Client → server frames:
        {"id": "<uuid>", "type": "chat"|"stream", "conversation_id": null|str,
         "request": {"model": "...", "messages": [...], "tools": null,
                     "tool_choice": null, "stream": bool}}
        {"id": "<uuid>", "type": "cancel"}

    Server → client frames (all carry the request id):
        {"id": "...", "type": "result", "data": <chat.completion>}
        {"id": "...", "type": "chunk", "data": <chat.completion.chunk>}
        {"id": "...", "type": "done"}
        {"id": "...", "type": "error", "error": {"message": "...", "type": "...", "code": "..."}}
    """
    import asyncio

    await websocket.accept()
    loop = asyncio.get_event_loop()

    def _run_chat(messages, tools, tool_choice, conversation_id):
        return router.chat(
            messages,
            tools=tools,
            tool_choice=tool_choice,
            conversation_id=conversation_id,
        )

    def _run_stream(messages, tools, tool_choice, conversation_id):
        return list(router.stream(
            messages,
            tools=tools,
            tool_choice=tool_choice,
            conversation_id=conversation_id,
        ))

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                frame = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "id": None,
                    "type": "error",
                    "error": {"message": "Invalid JSON", "type": "invalid_request"},
                }))
                continue

            request_id = frame.get("id")
            frame_type = frame.get("type")
            conversation_id = frame.get("conversation_id")
            request = frame.get("request", {}) or {}

            if frame_type == "cancel":
                # Best-effort cancel: the transport layer handles cancellation
                # when the client closes the WebSocket. No server-side state
                # to clean up for a single-request socket.
                continue

            if frame_type not in ("chat", "stream"):
                await websocket.send_text(json.dumps({
                    "id": request_id,
                    "type": "error",
                    "error": {
                        "message": f"Unknown frame type: {frame_type!r}",
                        "type": "invalid_request",
                    },
                }))
                continue

            messages = request.get("messages", [])
            tools = request.get("tools")
            tool_choice = request.get("tool_choice")

            try:
                if frame_type == "chat":
                    result = await loop.run_in_executor(
                        None, _run_chat, messages, tools, tool_choice, conversation_id
                    )
                    await websocket.send_text(json.dumps({
                        "id": request_id,
                        "type": "result",
                        "data": result,
                    }))
                else:  # stream
                    sse_lines = await loop.run_in_executor(
                        None, _run_stream, messages, tools, tool_choice, conversation_id
                    )
                    for line in sse_lines:
                        line = line.strip()
                        if not line or not line.startswith("data: "):
                            continue
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            await websocket.send_text(json.dumps({
                                "id": request_id,
                                "type": "done",
                            }))
                            break
                        try:
                            chunk = json.loads(data_str)
                        except json.JSONDecodeError:
                            continue
                        await websocket.send_text(json.dumps({
                            "id": request_id,
                            "type": "chunk",
                            "data": chunk,
                        }))
            except Exception as exc:
                log.warning("WebSocket chat error: %s", exc)
                await websocket.send_text(json.dumps({
                    "id": request_id,
                    "type": "error",
                    "error": {"message": str(exc), "type": "upstream_error"},
                }))
    except WebSocketDisconnect:
        pass


@app.get("/chat", response_class=HTMLResponse)
def chat_ui():
    """Serve the WebSocket chat web interface."""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Copilot Chat</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f172a;
            color: #f8fafc;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        header {
            background: #1e293b;
            border-bottom: 1px solid #334155;
            padding: 1rem 1.5rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        h1 { font-size: 1.125rem; font-weight: 600; letter-spacing: -0.01em; }
        .status {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.875rem;
        }
        .status-indicator {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #ef4444;
        }
        .status-indicator.connected { background: #22c55e; }
        .status-indicator.connecting { background: #eab308; animation: pulse 1.5s infinite; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
        main {
            flex: 1;
            overflow-y: auto;
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        .message {
            max-width: 70%;
            padding: 0.75rem 1rem;
            border-radius: 0.75rem;
            line-height: 1.5;
            font-size: 0.95rem;
            animation: fadeIn 0.2s ease;
        }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }
        .message.user {
            align-self: flex-end;
            background: #3b82f6;
            color: white;
            border-bottom-right-radius: 0.25rem;
        }
        .message.assistant {
            align-self: flex-start;
            background: #334155;
            color: #f1f5f9;
            border-bottom-left-radius: 0.25rem;
        }
        .message.error {
            align-self: flex-start;
            background: #7f1d1d;
            color: #fecaca;
        }
        .message.system {
            align-self: center;
            background: transparent;
            color: #64748b;
            font-size: 0.8rem;
            padding: 0.5rem;
            max-width: 100%;
            text-align: center;
        }
        .streaming::after {
            content: '';
            display: inline-block;
            width: 8px;
            height: 8px;
            background: currentColor;
            border-radius: 50%;
            margin-left: 4px;
            animation: blink 0.8s infinite;
        }
        @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
        .empty-state {
            align-self: center;
            color: #64748b;
            font-size: 0.95rem;
            margin-top: 2rem;
        }
        footer {
            background: #1e293b;
            border-top: 1px solid #334155;
            padding: 1rem 1.5rem;
            display: flex;
            gap: 0.75rem;
            align-items: center;
        }
        #input {
            flex: 1;
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 0.5rem;
            color: #f8fafc;
            padding: 0.625rem 0.875rem;
            font-size: 0.95rem;
            resize: none;
            font-family: inherit;
        }
        #input:focus { outline: none; border-color: #3b82f6; }
        button {
            background: #3b82f6;
            color: white;
            border: none;
            border-radius: 0.5rem;
            padding: 0.625rem 1.25rem;
            font-size: 0.95rem;
            font-weight: 500;
            cursor: pointer;
            white-space: nowrap;
        }
        button:hover { background: #2563eb; }
        button:disabled { background: #475569; cursor: not-allowed; }
        .conversation-id {
            font-size: 0.75rem;
            color: #64748b;
            font-family: monospace;
            margin-top: 0.25rem;
        }
        .typing {
            font-style: italic;
            color: #94a3b8;
        }
    </style>
</head>
<body>
    <header>
        <h1>Copilot Chat</h1>
        <div class="status" id="status">
            <span class="status-indicator connecting" id="statusDot"></span>
            <span id="statusText">Connecting...</span>
        </div>
    </header>
    <main id="messages">
        <div class="message system empty-state">Start a conversation by typing a message below.</div>
    </main>
    <footer>
        <textarea id="input" rows="1" placeholder="Type a message..." oninput="this.style.height = 'auto'; this.style.height = this.scrollHeight + 'px';"></textarea>
        <button id="sendBtn">Send</button>
    </footer>
    <script>
        (function() {
            const messagesEl = document.getElementById('messages');
            const inputEl = document.getElementById('input');
            const sendBtn = document.getElementById('sendBtn');
            const statusDot = document.getElementById('statusDot');
            const statusText = document.getElementById('statusText');

            let ws = null;
            let conversationId = null;
            let currentAssistantMsg = null;
            let currentAssistantContent = '';
            let pendingRequests = new Map();

            function wsUrl() {
                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                const host = window.location.host;
                return protocol + '//' + host + '/v1/chat/completions';
            }

            function connect() {
                setStatus('connecting', 'Connecting...');
                ws = new WebSocket(wsUrl());
                ws.onopen = () => {
                    setStatus('connected', 'Connected');
                    // Clear empty state
                    const empty = messagesEl.querySelector('.empty-state');
                    if (empty) empty.remove();
                };
                ws.onclose = () => {
                    setStatus(undefined, 'Disconnected');
                    ws = null;
                    // Reconnect after 2 seconds
                    setTimeout(connect, 2000);
                };
                ws.onerror = () => {
                    setStatus(undefined, 'Connection error');
                };
                ws.onmessage = (event) => {
                    try {
                        const frame = JSON.parse(event.data);
                        handleFrame(frame);
                    } catch (e) {
                        console.error('Invalid frame:', e);
                    }
                };
            }

            function setStatus(kind, text) {
                statusText.textContent = text;
                if (kind === 'connected') {
                    statusDot.className = 'status-indicator connected';
                } else if (kind === 'connecting') {
                    statusDot.className = 'status-indicator connecting';
                } else {
                    statusDot.className = 'status-indicator';
                }
            }

            function escapeHtml(text) {
                const div = document.createElement('div');
                div.textContent = text;
                return div.innerHTML;
            }

            function addUserMessage(text) {
                const div = document.createElement('div');
                div.className = 'message user';
                div.textContent = text;
                messagesEl.appendChild(div);
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function startAssistantMessage() {
                currentAssistantMsg = document.createElement('div');
                currentAssistantMsg.className = 'message assistant streaming';
                currentAssistantContent = '';
                messagesEl.appendChild(currentAssistantMsg);
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function appendAssistantText(text) {
                if (!currentAssistantMsg) {
                    startAssistantMessage();
                }
                currentAssistantContent += text;
                currentAssistantMsg.textContent = currentAssistantContent;
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function finishAssistantMessage(id) {
                if (currentAssistantMsg) {
                    currentAssistantMsg.className = currentAssistantMsg.className.replace(' streaming', '');
                    if (id) {
                        const cidDiv = document.createElement('div');
                        cidDiv.className = 'conversation-id';
                        cidDiv.textContent = id;
                        currentAssistantMsg.appendChild(cidDiv);
                    }
                    currentAssistantMsg = null;
                    currentAssistantContent = '';
                }
            }

            function showError(message) {
                const div = document.createElement('div');
                div.className = 'message error';
                div.textContent = 'Error: ' + escapeHtml(message);
                messagesEl.appendChild(div);
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function handleFrame(frame) {
                const id = frame.id;
                const type = frame.type;

                if (type === 'result') {
                    if (pendingRequests.has(id)) {
                        pendingRequests.delete(id);
                    }
                    if (frame.data && frame.data.choices && frame.data.choices[0]) {
                        const content = frame.data.choices[0].message?.content || '';
                        appendAssistantText(content);
                    }
                    if (frame.conversation_id) {
                        conversationId = frame.conversation_id;
                    }
                    finishAssistantMessage(frame.conversation_id);
                } else if (type === 'chunk') {
                    if (frame.data && frame.data.choices && frame.data.choices[0]) {
                        const delta = frame.data.choices[0].delta || {};
                        if (delta.content) {
                            appendAssistantText(delta.content);
                        }
                    }
                } else if (type === 'done') {
                    finishAssistantMessage(conversationId);
                } else if (type === 'error') {
                    finishAssistantMessage();
                    showError(frame.error?.message || 'Unknown error');
                    if (pendingRequests.has(id)) {
                        pendingRequests.delete(id);
                    }
                }
            }

            function sendMessage() {
                const text = inputEl.value.trim();
                if (!text || !ws || ws.readyState !== WebSocket.OPEN) return;

                inputEl.value = '';
                inputEl.style.height = 'auto';
                sendBtn.disabled = true;

                addUserMessage(text);

                const requestId = crypto.randomUUID?.() || Math.random().toString(36).substr(2, 9);
                const frame = {
                    id: requestId,
                    type: 'stream',
                    conversation_id: conversationId,
                    request: {
                        model: 'copilot',
                        messages: [{ role: 'user', content: text }],
                        tools: null,
                        tool_choice: null,
                        stream: true,
                    },
                };
                pendingRequests.set(requestId, true);
                ws.send(JSON.stringify(frame));
            }

            sendBtn.addEventListener('click', sendMessage);

            inputEl.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                }
            });

            connect();
        })();
    </script>
</body>
</html>
"""


@app.get("/version")
def get_version():
    return {"version": app.version}


@app.get("/")
def root():
    return {"service": "Copilot OpenAI-compatible API", "endpoints": ["/v1/models", "/v1/chat/completions", "/version"]}


@app.get("/admin", response_class=HTMLResponse)
def admin_ui():
    """Serve the Admin UI."""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Open Router Admin</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body { background-color: #0f172a; color: #f8fafc; }
        .card { background-color: #1e293b; border: 1px solid #334155; }
        .input-field { background-color: #0f172a; border: 1px solid #334155; color: #f8fafc; }
    </style>
</head>
<body class="p-8">
    <div class="max-w-4xl mx-auto">
        <header class="mb-8 flex justify-between items-center">
            <h1 class="text-3xl font-bold text-white">Open Router <span class="text-blue-400">Admin</span></h1>
            <div id="status" class="text-sm px-3 py-1 rounded-full bg-green-900 text-green-300">Connected</div>
        </header>

        <div class="card rounded-xl p-6 shadow-xl">
            <h2 class="text-xl font-semibold mb-6 text-slate-300">Server Configuration</h2>
            <form id="config-form" class="space-y-6">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">Provider Priority (comma-separated)</label>
                        <input type="text" name="PROVIDER_PRIORITY" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">Default Model Name</label>
                        <input type="text" name="MODEL_NAME" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">Rate Limit (RPM)</label>
                        <input type="number" name="RATE_LIMIT_RPM" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">Rate Limit Burst</label>
                        <input type="number" name="RATE_LIMIT_BURST" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">OpenAI Base URL</label>
                        <input type="text" name="OPENAI_BASE_URL" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">OpenRouter Base URL</label>
                        <input type="text" name="OPENROUTER_BASE_URL" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">Google Base URL</label>
                        <input type="text" name="GOOGLE_BASE_URL" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">NVIDIA Base URL</label>
                        <input type="text" name="NVIDIA_BASE_URL" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">OpenCode Zen Base URL</label>
                        <input type="text" name="OPENCODE_ZEN_BASE_URL" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                    <div class="flex flex-col">
                        <label class="text-sm font-medium text-slate-400 mb-2">Ollama Base URL</label>
                        <input type="text" name="OLLAMA_BASE_URL" class="input-field p-2 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                    </div>
                </div>
                <div class="flex justify-end pt-4">
                    <button type="submit" class="bg-blue-600 hover:bg-blue-500 text-white font-bold py-2 px-6 rounded-lg transition-colors">
                        Save Configuration
                    </button>
                </div>
            </form>
        </div>

        <div class="mt-8 card rounded-xl p-6 shadow-xl">
            <h2 class="text-xl font-semibold mb-4 text-slate-300">Active Model Pool</h2>
            <div id="model-list" class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <!-- Models will be loaded here -->
                <div class="text-slate-500 italic">Loading models...</div>
            </div>
        </div>

        <div class="mt-8 card rounded-xl p-6 shadow-xl">
            <h2 class="text-xl font-semibold mb-4 text-slate-300">Model Configuration <span class="text-sm text-slate-500">(provider-grouped JSON)</span></h2>
            <div class="mb-2 text-sm text-slate-400" id="model-config-path"></div>
            <textarea id="model-config-editor" class="input-field p-3 rounded-lg w-full font-mono text-sm" rows="12" spellcheck="false"></textarea>
            <div class="flex justify-end pt-4 gap-3">
                <button id="model-config-reload-btn" class="bg-slate-600 hover:bg-slate-500 text-white font-bold py-2 px-4 rounded-lg transition-colors text-sm">
                    Reload from Disk
                </button>
                <button id="model-config-save-btn" class="bg-green-600 hover:bg-green-500 text-white font-bold py-2 px-6 rounded-lg transition-colors">
                    Save Model Config
                </button>
            </div>
            <div id="model-config-status" class="mt-2 text-sm"></div>
        </div>

        <div class="mt-8 card rounded-xl p-6 shadow-xl">
            <h2 class="text-xl font-semibold mb-4 text-slate-300">Token Usage <span class="text-sm text-slate-500">(per provider)</span></h2>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6" id="usage-summary">
                <div class="text-slate-500 italic col-span-3">No usage data yet</div>
            </div>
            <div class="w-full" style="height: 300px;">
                <canvas id="usage-chart"></canvas>
            </div>
        </div>
    </div>

    <script>
        async function loadConfig() {
            try {
                const res = await fetch('/admin/config');
                const config = await res.json();
                const form = document.getElementById('config-form');
                
                Object.entries(config).forEach(([key, value]) => {
                    const input = form.elements[key];
                    if (input) input.value = value;
                });
                
                loadModels();
            } catch (e) {
                document.getElementById('status').textContent = 'Error loading config';
                document.getElementById('status').className = 'text-sm px-3 py-1 rounded-full bg-red-900 text-red-300';
            }
        }

        async function loadModels() {
            try {
                const res = await fetch('/v1/models');
                const data = await res.json();
                const container = document.getElementById('model-list');
                container.innerHTML = '';
                
                data.data.forEach(m => {
                    const div = document.createElement('div');
                    div.className = 'p-3 rounded-lg bg-slate-800 border border-slate-700 text-sm text-slate-300';
                    div.textContent = m.id;
                    container.appendChild(div);
                });
            } catch (e) {
                console.error('Failed to load models', e);
            }
        }

        document.getElementById('config-form').onsubmit = async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const config = {};
            formData.forEach((value, key) => {
                // Try to parse numbers
                if (!isNaN(value) && value.trim() !== '') {
                    config[key] = value.includes('.') ? parseFloat(value) : parseInt(value, 10);
                } else {
                    config[key] = value;
                }
            });

            try {
                const res = await fetch('/admin/config', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(config)
                });
                if (res.ok) {
                    alert('Configuration saved and server reloaded!');
                    loadModels();
                } else {
                    throw new Error('Failed to save');
                }
            } catch (e) {
                alert('Error saving configuration: ' + e.message);
            }
        };

        async function loadModelConfig() {
            try {
                const [configRes, dataRes] = await Promise.all([
                    fetch('/admin/config'),
                    fetch('/admin/model-config')
                ]);
                const config = await configRes.json();
                const data = await dataRes.json();
                const pathLabel = document.getElementById('model-config-path');
                pathLabel.textContent = 'Path: ' + (config.MODEL_CONFIG_PATH || 'config/models.json');
                document.getElementById('model-config-editor').value = JSON.stringify(data, null, 2);
            } catch (e) {
                document.getElementById('model-config-editor').value = '{}';
            }
        }

        document.getElementById('model-config-save-btn').onclick = async () => {
            const btn = document.getElementById('model-config-save-btn');
            const status = document.getElementById('model-config-status');
            btn.disabled = true;
            btn.textContent = 'Saving...';
            try {
                const raw = document.getElementById('model-config-editor').value;
                const parsed = JSON.parse(raw);
                const res = await fetch('/admin/model-config', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(parsed)
                });
                if (res.ok) {
                    status.textContent = 'Saved and server reloaded ✓';
                    status.className = 'mt-2 text-sm text-green-400';
                    loadModels();
                } else {
                    const err = await res.json();
                    throw new Error(err.error || 'Save failed');
                }
            } catch (e) {
                status.textContent = 'Error: ' + e.message;
                status.className = 'mt-2 text-sm text-red-400';
            } finally {
                btn.disabled = false;
                btn.textContent = 'Save Model Config';
            }
        };

        document.getElementById('model-config-reload-btn').onclick = () => {
            loadModelConfig();
            document.getElementById('model-config-status').textContent = 'Reloaded from disk ✓';
            document.getElementById('model-config-status').className = 'mt-2 text-sm text-green-400';
        };

        loadConfig();
        loadModelConfig();
        loadTokenUsage();
        setInterval(loadTokenUsage, 15000);

        let usageChart = null;

        async function loadTokenUsage() {
            try {
                const res = await fetch('/admin/token-usage');
                const stats = await res.json();
                const summaryDiv = document.getElementById('usage-summary');
                const labels = Object.keys(stats);
                
                if (labels.length === 0) {
                    summaryDiv.innerHTML = '<div class="text-slate-500 italic col-span-3">No usage data yet</div>';
                    return;
                }

                summaryDiv.innerHTML = labels.map(label => {
                    const s = stats[label];
                    return `<div class="p-3 rounded-lg bg-slate-800 border border-slate-700">
                        <div class="text-xs text-slate-400 uppercase tracking-wide">${label}</div>
                        <div class="text-lg font-bold text-blue-400 mt-1">${s.total_tokens.toLocaleString()}</div>
                        <div class="text-xs text-slate-500 mt-1">${s.request_count} reqs | P:${s.prompt_tokens.toLocaleString()} C:${s.completion_tokens.toLocaleString()}</div>
                    </div>`;
                }).join('');

                const ctx = document.getElementById('usage-chart').getContext('2d');
                const colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4'];
                
                if (usageChart) usageChart.destroy();
                usageChart = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: labels,
                        datasets: [
                            {
                                label: 'Prompt Tokens',
                                data: labels.map(l => stats[l].prompt_tokens),
                                backgroundColor: colors.slice(0, labels.length),
                                borderRadius: 4,
                            },
                            {
                                label: 'Completion Tokens',
                                data: labels.map(l => stats[l].completion_tokens),
                                backgroundColor: colors.slice(0, labels.length).map(c => c + '99'),
                                borderRadius: 4,
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                labels: { color: '#94a3b8' }
                            }
                        },
                        scales: {
                            x: {
                                stacked: true,
                                ticks: { color: '#94a3b8' },
                                grid: { color: '#1e293b' }
                            },
                            y: {
                                stacked: true,
                                ticks: { color: '#94a3b8' },
                                grid: { color: '#1e293b' }
                            }
                        }
                    }
                });
            } catch (e) {
                console.error('Failed to load token usage', e);
            }
        }
    </script>
</body>
</html>
    """


@app.get("/admin/config")
def get_config():
    """Return the current merged configuration."""
    return config._cached_config


@app.post("/admin/config")
def set_config(cfg: dict = Body(...)):
    """Update the JSON config and reload the server state."""
    try:
        config.reload()
        return {"status": "ok", "config": config._cached_config}
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={"error": str(exc)}
        )


@app.get("/admin/model-config")
def get_model_config():
    """Return the raw provider-grouped model config JSON."""
    path = config.get("MODEL_CONFIG_PATH")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return JSONResponse(data)
    except FileNotFoundError:
        return JSONResponse({})
    except Exception as exc:
        return JSONResponse(status_code=500, content={"error": str(exc)})


@app.post("/admin/model-config")
def set_model_config(cfg: dict = Body(...)):
    """Write the provider-grouped model config and reload the server."""
    path = config.get("MODEL_CONFIG_PATH")
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        reload_server_state()
        return {"status": "ok", "path": path}
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={"error": str(exc)}
        )

@app.get("/admin/token-usage")
def get_token_usage():
    """Return token usage stats per provider."""
    return token_tracker.get_stats()


# --------------------------------------------------------------------------- coding agent integration

try:
    from coding_agent.web import create_agent_app as _create_agent_app
    from coding_agent.agent import CodingAgent
    from coding_agent.config import AgentConfig

    # Mount the coding-agent web UI + session API under /agent.
    # The agent consumes this very API (base_url defaults to http://localhost:8000).
    _agent_app = _create_agent_app()
    app.mount("/agent", _agent_app)

    _agent_sessions: dict[str, CodingAgent] = {}


    @app.post("/v1/agent/run")
    async def agent_run(req: dict):
        """Trigger the coding agent to consume this API and solve a task.

        Body: { "message": "<task>", "session_id": "<optional existing id>" }

        Streams back REACT events (text deltas, tool results, finish) as SSE.
        The CodingAgent calls POST /v1/chat/completions on this same server,
        executes tool results locally, and feeds them back — a closed loop.

        Runs the blocking agent loop in a producer thread so the async endpoint
        doesn't hold a uvicorn worker thread while waiting on upstream HTTP —
        avoiding threadpool deadlock when the agent calls itself.
        """
        import asyncio
        import json as _json
        import queue
        import threading

        message = req.get("message", "")
        session_id = req.get("session_id")

        if session_id and session_id in _agent_sessions:
            agent = _agent_sessions[session_id]
        else:
            agent = CodingAgent(config=AgentConfig())
            session_id = agent.conversation_id or f"agent-{len(_agent_sessions)}"
            _agent_sessions[session_id] = agent

        q: "queue.Queue[dict | None]" = queue.Queue()

        def producer():
            """Run the blocking agent loop in a thread, pushing events to q."""
            try:
                for ev in agent.stream_events(message):
                    q.put(ev)
            finally:
                q.put(None)  # sentinel: stream complete

        thread = threading.Thread(target=producer, daemon=True)
        thread.start()

        async def event_stream():
            while True:
                ev = await asyncio.to_thread(q.get)
                if ev is None:
                    break
                yield f"data: {_json.dumps(ev)}\n\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

except ImportError:
    # coding_agent is optional; the core API works without it.
    pass

