"""Web interface for the coding agent.

A small FastAPI app that exposes the :class:`~coding_agent.agent.CodingAgent`
REACT loop over HTTP with Server-Sent Events streaming, plus a single-page
HTML/JS frontend.

Run standalone::

    python -m coding_agent.web

Or mount into your existing Copilot API server (``server/api.py``)::

    from coding_agent.web import create_agent_app
    app.mount("/agent", create_agent_app())

Endpoints:
    GET    /agents                      — list sessions
    POST   /agents                      — create a session (json: {config overrides})
    POST   /agents/{session_id}/chat    — stream a turn (SSE)
    DELETE /agents/{session_id}         — delete a session
    GET    /agents/{session_id}/tools   — list available tools
"""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel

from .agent import CodingAgent
from .config import AgentConfig
from .tools import ToolRegistry


# ------------------------------------------------------------------ session state

@dataclass
class AgentSession:
    """One user session: a CodingAgent plus metadata."""

    session_id: str
    agent: CodingAgent
    created_at: float = field(default_factory=time.time)
    message_count: int = 0


class SessionManager:
    """In-memory session store (one CodingAgent per session)."""

    def __init__(self) -> None:
        self._sessions: dict[str, AgentSession] = {}

    def create(self, config: AgentConfig | None = None) -> AgentSession:
        session_id = uuid.uuid4().hex
        agent = CodingAgent(config=config or AgentConfig())
        session = AgentSession(session_id=session_id, agent=agent)
        self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> AgentSession:
        session = self._sessions.get(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        return session

    def delete(self, session_id: str) -> None:
        if session_id not in self._sessions:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        session = self._sessions.pop(session_id)
        session.agent.close()

    def list_sessions(self) -> list[dict[str, Any]]:
        return [
            {
                "session_id": s.session_id,
                "created_at": s.created_at,
                "message_count": s.message_count,
                "conversation_id": s.agent.conversation_id,
                "model": s.agent.config.model,
                "base_url": s.agent.config.base_url,
            }
            for s in self._sessions.values()
        ]


manager = SessionManager()


# ------------------------------------------------------------------ request/response models

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None  # omit to create a new session


class CreateSessionRequest(BaseModel):
    base_url: str | None = None
    model: str | None = None
    max_turns: int | None = None
    allow_path: list[str] | None = None


# ------------------------------------------------------------------ FastAPI app

def create_agent_app() -> FastAPI:
    app = FastAPI(title="Coding Agent", version="0.1.0")

    @app.get("/", response_class=HTMLResponse)
    def ui():
        return HTMLResponse(_HTML)

    @app.get("/agents")
    def list_agents():
        return {"sessions": manager.list_sessions()}

    @app.post("/agents")
    def create_agent(req: CreateSessionRequest | None = None):
        config = AgentConfig()
        if req:
            if req.base_url is not None:
                config.base_url = req.base_url
            if req.model is not None:
                config.model = req.model
            if req.max_turns is not None:
                config.max_turns = req.max_turns
            if req.allow_path is not None:
                config.allow_paths = req.allow_path
        session = manager.create(config)
        return {
            "session_id": session.session_id,
            "created_at": session.created_at,
            "model": session.agent.config.model,
            "base_url": session.agent.config.base_url,
        }

    @app.post("/agents/{session_id}/chat")
    def chat(session_id: str, req: ChatRequest):
        session = manager.get(session_id)

        # Reuse or create the agent for this session. If the caller supplied a
        # session_id that doesn't exist, 404 is raised above.
        agent = session.agent

        if req.session_id and req.session_id != session_id:
            # Client asked to switch into another session mid-request — create it.
            target = manager.get(req.session_id)
            agent = target.agent
            session_id = req.session_id
            session = target

        def event_stream():
            for ev in agent.stream_events(req.message):
                session.message_count += 1
                yield f"data: {json.dumps(ev)}\n\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.delete("/agents/{session_id}")
    def delete_agent(session_id: str):
        manager.delete(session_id)
        return {"status": "ok"}

    @app.get("/agents/{session_id}/tools")
    def list_tools(session_id: str):
        session = manager.get(session_id)
        return {"tools": session.agent.registry.list_names()}

    return app


app = create_agent_app()


# ------------------------------------------------------------------ frontend HTML

_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Coding Agent</title>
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
            padding: 0.75rem 1.5rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        h1 { font-size: 1rem; font-weight: 600; letter-spacing: -0.01em; }
        .pill {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            background: #334155;
            border: 1px solid #475569;
            border-radius: 999px;
            padding: 0.2rem 0.75rem;
            font-size: 0.75rem;
            color: #94a3b8;
        }
        .pill.connected { color: #22c55e; border-color: #22c55e; }
        .pill.error { color: #ef4444; border-color: #ef4444; }
        main {
            flex: 1;
            overflow-y: auto;
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        .message {
            max-width: 80%;
            padding: 0.75rem 1rem;
            border-radius: 0.75rem;
            line-height: 1.5;
            font-size: 0.95rem;
            animation: fadeIn 0.2s ease;
            white-space: pre-wrap;
        }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; } }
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
        .message.tool {
            align-self: flex-start;
            background: #1e1b4b;
            border: 1px solid #4338ca;
            color: #c7d2fe;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 0.85rem;
            max-width: 80%;
        }
        .message.tool .name {
            font-weight: 700;
            color: #a5b4fc;
            margin-bottom: 0.25rem;
            text-transform: uppercase;
            font-size: 0.7rem;
            letter-spacing: 0.05em;
        }
        .message.tool.ok .badge { color: #22c55e; }
        .message.tool.error .badge { color: #ef4444; }
        .streaming::after {
            content: '';
            display: inline-block;
            width: 8px; height: 8px; background: currentColor;
            border-radius: 50%; margin-left: 4px;
            animation: blink 0.8s infinite;
        }
        @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
        .empty-state {
            align-self: center;
            color: #64748b;
            font-size: 0.95rem;
            margin-top: 2rem;
        }
        .meta {
            font-size: 0.7rem;
            color: #64748b;
            margin-top: 0.25rem;
            font-family: monospace;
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
        .toolbar {
            display: flex;
            gap: 0.5rem;
            align-items: center;
            margin-bottom: 0.5rem;
        }
        select {
            background: #0f172a;
            border: 1px solid #334155;
            color: #f8fafc;
            padding: 0.4rem 0.6rem;
            border-radius: 0.4rem;
            font-size: 0.85rem;
        }
        .hint {
            font-size: 0.75rem;
            color: #64748b;
        }
    </style>
</head>
<body>
    <header>
        <h1>Coding Agent</h1>
        <div class="pill" id="status">
            <span class="status-indicator" id="statusDot" style="display:inline-block;width:8px;height:8px;border-radius:50%;background:#ef4444;"></span>
            <span id="statusText">Disconnected</span>
        </div>
    </header>
    <main id="messages">
        <div class="message system empty-state">Start a new session and send a message.</div>
    </main>
    <footer>
        <div class="toolbar">
            <select id="sessionSelect"></select>
            <button id="newSessionBtn">New session</button>
        </div>
        <textarea id="input" rows="1" placeholder="Ask the agent to write, edit, or run code..."
            oninput="this.style.height = 'auto'; this.style.height = this.scrollHeight + 'px';"></textarea>
        <button id="sendBtn">Send</button>
    </footer>
    <script>
        (function() {
            const messagesEl = document.getElementById('messages');
            const inputEl = document.getElementById('input');
            const sendBtn = document.getElementById('sendBtn');
            const sessionSelect = document.getElementById('sessionSelect');
            const newSessionBtn = document.getElementById('newSessionBtn');
            const statusDot = document.getElementById('statusDot');
            const statusText = document.getElementById('statusText');

            let sessionId = null;
            let currentAssistantMsg = null;
            let currentToolMsg = null;

            function setStatus(kind, text) {
                statusText.textContent = text;
                statusDot.className = 'status-indicator';
                statusDot.style.display = 'inline-block';
                statusDot.style.width = '8px';
                statusDot.style.height = '8px';
                statusDot.style.borderRadius = '50%';
                if (kind === 'connected') {
                    statusDot.style.background = '#22c55e';
                } else if (kind === 'connecting') {
                    statusDot.style.background = '#eab308';
                } else {
                    statusDot.style.background = '#ef4444';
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
                messagesEl.appendChild(currentAssistantMsg);
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function appendAssistantText(text) {
                if (!currentAssistantMsg) {
                    startAssistantMessage();
                }
                currentAssistantMsg.textContent += text;
                currentAssistantMsg.className = currentAssistantMsg.className.replace(' streaming', '');
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function finishAssistantMessage() {
                if (currentAssistantMsg) {
                    currentAssistantMsg.className = currentAssistantMsg.className.replace(' streaming', '');
                    currentAssistantMsg = null;
                }
            }

            function addToolResult(name, ok, output) {
                const div = document.createElement('div');
                div.className = 'message tool ' + (ok ? 'ok' : 'error');
                const truncated = output.length > 2000 ? output.slice(0, 2000) + '\\n...(truncated)' : output;
                div.innerHTML = '<div class="name">' + escapeHtml(name) +
                    ' <span class="badge">' + (ok ? 'ok' : 'error') + '</span></div>' +
                    '<div>' + escapeHtml(truncated) + '</div>';
                messagesEl.appendChild(div);
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function showError(message) {
                const div = document.createElement('div');
                div.className = 'message assistant';
                div.textContent = 'Error: ' + escapeHtml(message);
                messagesEl.appendChild(div);
                messagesEl.scrollTop = messagesEl.scrollHeight;
            }

            function clearMessages() {
                messagesEl.innerHTML = '';
                currentAssistantMsg = null;
                currentToolMsg = null;
            }

            async function loadSessions() {
                try {
                    const res = await fetch('agents');
                    const data = await res.json();
                    sessionSelect.innerHTML = '';
                    data.sessions.forEach(s => {
                        const opt = document.createElement('option');
                        opt.value = s.session_id;
                        opt.textContent = 'Session ' + s.session_id.slice(0, 8) + ' (' + s.message_count + ' msgs)';
                        sessionSelect.appendChild(opt);
                    });
                    if (data.sessions.length && !sessionId) {
                        sessionId = data.sessions[0].session_id;
                        sessionSelect.value = sessionId;
                        clearMessages();
                    }
                } catch (e) {
                    console.error('Failed to load sessions', e);
                }
            }

            async function createSession() {
                try {
                    const res = await fetch('agents', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({}),
                    });
                    const data = await res.json();
                    sessionId = data.session_id;
                    await loadSessions();
                    sessionSelect.value = sessionId;
                    clearMessages();
                    setStatus('connected', 'Connected');
                } catch (e) {
                    setStatus('error', 'Error');
                    showError('Failed to create session: ' + e.message);
                }
            }

            function handleFrame(frame) {
                if (frame.type === 'turn') {
                    // turn started
                } else if (frame.type === 'delta') {
                    appendAssistantText(frame.delta);
                } else if (frame.type === 'tool_result') {
                    addToolResult(frame.name, frame.ok, frame.output);
                } else if (frame.type === 'error') {
                    showError(frame.message);
                    finishAssistantMessage();
                } else if (frame.type === 'done') {
                    finishAssistantMessage();
                } else if (frame.type === 'finish') {
                    // informational
                }
            }

            async function sendMessage() {
                const text = inputEl.value.trim();
                if (!text || !sessionId) return;
                inputEl.value = '';
                inputEl.style.height = 'auto';
                sendBtn.disabled = true;

                addUserMessage(text);

                try {
                    const res = await fetch('agents/' + sessionId + '/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message: text, session_id: sessionId }),
                    });
                    if (!res.ok) {
                        throw new Error('HTTP ' + res.status);
                    }
                    const reader = res.body.getReader();
                    const decoder = new TextDecoder();
                    let buf = '';
                    while (true) {
                        const { done, value } = await reader.read();
                        if (done) break;
                        buf += decoder.decode(value, { stream: true });
                        const lines = buf.split('\\n');
                        buf = lines.pop() || '';
                        for (const line of lines) {
                            if (!line.startsWith('data: ')) continue;
                            try {
                                const frame = JSON.parse(line.slice(6));
                                handleFrame(frame);
                            } catch (e) {
                                console.error('Invalid frame', e);
                            }
                        }
                    }
                } catch (e) {
                    showError('Request failed: ' + e.message);
                } finally {
                    sendBtn.disabled = false;
                    inputEl.focus();
                }
            }

            sendBtn.addEventListener('click', sendMessage);
            inputEl.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                }
            });
            newSessionBtn.addEventListener('click', createSession);
            sessionSelect.addEventListener('change', (e) => {
                sessionId = e.target.value;
                clearMessages();
                setStatus('connected', 'Connected');
            });

            // Init
            createSession();
        })();
    </script>
</body>
</html>"""


def run(host: str = "127.0.0.1", port: int = 8765, **uvicorn_kwargs) -> None:
    """Run the coding-agent web app with uvicorn."""
    import uvicorn

    uvicorn.run(app, host=host, port=port, **uvicorn_kwargs)


if __name__ == "__main__":
    run()
