"""Configuration for the coding agent.

Reads from environment variables with sensible defaults so the agent can be
configured without editing code. All values can be overridden per-instance.
"""

import os
from dataclasses import dataclass, field


@dataclass
class AgentConfig:
    # API
    base_url: str = os.environ.get("COPILOT_API_BASE_URL", "http://localhost:8000")
    chat_endpoint: str = "/v1/chat/completions"
    models_endpoint: str = "/v1/models"
    model: str = os.environ.get("COPILOT_MODEL", "copilot")
    timeout_seconds: float = float(os.environ.get("COPILOT_TIMEOUT", "300"))
    stream_timeout_seconds: float = float(os.environ.get("COPILOT_STREAM_TIMEOUT", "600"))

    # Conversation
    conversation_id: str | None = None  # None = start a fresh conversation
    max_turns: int = int(os.environ.get("CODING_AGENT_MAX_TURNS", "25"))  # REACT loop cap
    max_messages: int = int(os.environ.get("CODING_AGENT_MAX_MESSAGES", "25"))  # history trim

    # Behaviour
    temperature: float = 0.0  # coding should be deterministic
    tool_choice: str = "required"  # "required" | "auto" | "none"

    # Directories the agent is allowed to touch (empty = allow everywhere)
    allow_paths: list[str] = field(default_factory=list)

    def headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        }
