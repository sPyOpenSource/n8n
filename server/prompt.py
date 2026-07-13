"""Flatten an OpenAI ``messages`` array into a single Copilot prompt.

Copilot's protocol has no role/system channel — it takes one prompt string per
turn — so we collapse the whole conversation into one piece of text.
"""

from typing import Any, List, Optional, Union

from .schemas import ChatMessage


def content_text(content: Optional[Union[str, List[Any]]]) -> str:
    """Extract plain text from a message's content (string or content-parts)."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    parts = []
    for part in content:
        if isinstance(part, dict):
            if part.get("type") == "text":
                parts.append(part.get("text", ""))
        else:
            parts.append(str(part))
    return "\n".join(p for p in parts if p)


def trim_messages(messages: list[dict], max_messages: int = 15) -> list[dict]:
    """Keep system prompts + last N messages for token reduction.

    Always preserves every ``system`` role message (they carry AGENTS.md,
    LSP data, etc.). From the remaining messages only the most recent
    ``max_messages`` are kept — older conversational context is dropped.

    Set ``max_messages`` to 0 to drop all conversational context (system
    prompts are still preserved). Pass ``max_messages=None`` to disable
    trimming entirely.

    This is the primary lever for controlling token consumption when the
    conversation has grown long (e.g. after many opencode tool loops).
    """
    if max_messages is None or not messages:
        return messages

    system = [m for m in messages if m.get("role") == "system"]
    non_system = [m for m in messages if m.get("role") != "system"]

    if len(non_system) <= max_messages:
        return messages

    trimmed = non_system[-max_messages:] if max_messages > 0 else []
    return system + trimmed


_STOPWORDS = frozenset({
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "as", "into", "it", "its", "very",
})


def _tokenize(text: str) -> set:
    """Lowercase word set with stopwords removed."""
    import re
    words = re.findall(r"[a-z']+", text.lower())
    return {w for w in words if w not in _STOPWORDS}


def _jaccard(a: set, b: set) -> float:
    """Jaccard similarity between two sets."""
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def _remove_empty(messages: list) -> list:
    """Stage 1: Drop messages with empty/null/whitespace-only content."""
    result = []
    for m in messages:
        content = m.get("content")
        if content is None:
            continue
        if isinstance(content, str) and not content.strip():
            continue
        result.append(m)
    return result


def _dedup(messages: list, threshold: float = 0.9) -> list:
    """Stage 2: Remove consecutive near-duplicates, keeping the last."""
    if len(messages) < 2:
        return messages

    result = [messages[0]]
    for m in messages[1:]:
        prev = result[-1]
        if m.get("role") == prev.get("role"):
            words_a = _tokenize(str(prev.get("content", "")))
            words_b = _tokenize(str(m.get("content", "")))
            if _jaccard(words_a, words_b) > threshold:
                result[-1] = m
                continue
        result.append(m)
    return result


def _truncate(messages: list, max_chars: int = 2000) -> list:
    """Stage 3: Truncate oversized non-system messages to head+tail."""
    result = []
    for m in messages:
        if m.get("role") == "system":
            result.append(m)
            continue
        content = m.get("content", "")
        if isinstance(content, str) and len(content) > max_chars:
            head_size = int(max_chars * 0.8)
            tail_size = max_chars - head_size
            truncated = content[:head_size] + "... [truncated] ..." + content[-tail_size:]
            result.append({**m, "content": truncated})
        else:
            result.append(m)
    return result


def _relevance_filter(messages: list, threshold: float = 0.1,
                      min_keep: int = 5) -> list:
    """Stage 4: Drop low-relevance messages, keeping system + recent + min_keep."""
    if not messages:
        return messages

    # Find the latest user message for keyword extraction
    latest_user_idx = None
    for i in range(len(messages) - 1, -1, -1):
        if messages[i].get("role") == "user":
            latest_user_idx = i
            break

    if latest_user_idx is None:
        return messages

    user_keywords = _tokenize(str(messages[latest_user_idx].get("content", "")))
    if not user_keywords:
        return messages

    system = [m for m in messages if m.get("role") == "system"]
    non_system = [m for m in messages if m.get("role") != "system"]

    # Always keep last min_keep messages
    keep_from = max(0, len(non_system) - min_keep)
    kept = non_system[keep_from:]
    candidate = non_system[:keep_from]

    # Filter candidates by relevance
    for m in candidate:
        msg_words = _tokenize(str(m.get("content", "")))
        if _jaccard(msg_words, user_keywords) >= threshold:
            kept.append(m)

    # Sort to preserve original order: system first, then non-system in original order
    non_system_indices = {id(m): i for i, m in enumerate(non_system)}
    kept.sort(key=lambda m: non_system_indices.get(id(m), 0))

    return system + kept


def compress_messages(messages: list, enabled: bool = True,
                      max_chars: int = 2000, relevance_threshold: float = 0.1,
                      min_keep: int = 5, dedup_threshold: float = 0.9) -> list:
    """4-stage compression pipeline."""
    if not enabled or not messages:
        return messages

    result = _remove_empty(messages)
    result = _dedup(result, threshold=dedup_threshold)
    result = _truncate(result, max_chars=max_chars)
    result = _relevance_filter(result, threshold=relevance_threshold, min_keep=min_keep)

    if not result:
        # Safety: never return empty — fall back to system + last user message
        system = [m for m in messages if m.get("role") == "system"]
        last_user = next((m for m in reversed(messages) if m.get("role") == "user"), None)
        result = system + ([last_user] if last_user else [])

    return result


def messages_to_prompt(messages: List[ChatMessage]) -> str:
    """Flatten an OpenAI ``messages`` array into a single Copilot prompt."""
    system = "\n\n".join(
        content_text(m.content) for m in messages if m.role == "system" and m.content
    )
    convo = [m for m in messages if m.role != "system"]

    if len(convo) == 1 and convo[0].role == "user":
        body = content_text(convo[0].content)  # simple single-turn request
    else:
        lines = []
        for m in convo:
            label = "User" if m.role == "user" else "Assistant"
            lines.append(f"{label}: {content_text(m.content)}")
        lines.append("Assistant:")  # cue Copilot to continue
        body = "\n".join(lines)

    if system and body:
        return f"{system}\n\n{body}"
    return system or body
