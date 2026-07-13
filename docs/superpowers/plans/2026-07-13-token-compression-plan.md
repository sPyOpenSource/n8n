# Inbound Token Compression Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a 4-stage compression pipeline that reduces token usage on inbound messages before they reach providers.

**Architecture:** A new `compress_messages()` function in `server/prompt.py` runs after `trim_messages()`. It removes empty messages, deduplicates similar messages, truncates oversized tool results, and drops messages irrelevant to the current user request via keyword scoring. All tuning exposed via config.

**Tech Stack:** Python 3.9+, no new dependencies.

## Global Constraints
- Python 3.9+ (no `match` statements, no `|` union types)
- No new pip dependencies
- All config via env vars or JSON, highest priority = env vars
- Must not break existing `trim_messages()` or `messages_to_prompt()`

---

### Task 1: Add compression config keys

**Files:**
- Modify: `server/config.py:15-28` (DEFAULTS dict)
- Test: `tests/test_compress.py`

**Interfaces:**
- Consumes: nothing
- Produces: `config.get("COMPRESS_ENABLED")`, `config.get("COMPRESS_MAX_CHARS")`, `config.get("COMPRESS_RELEVANCE_THRESHOLD")`, `config.get("COMPRESS_MIN_KEEP")`, `config.get("COMPRESS_DEDUP_THRESHOLD")`

- [ ] **Step 1: Write the failing test**

Create `tests/test_compress.py`:

```python
"""Tests for inbound token compression pipeline."""

import pytest
from server.config import config


class TestConfig:
    def test_compress_enabled_default(self):
        assert config.get("COMPRESS_ENABLED") is True

    def test_compress_max_chars_default(self):
        assert config.get("COMPRESS_MAX_CHARS") == 2000

    def test_compress_relevance_threshold_default(self):
        assert config.get("COMPRESS_RELEVANCE_THRESHOLD") == 0.1

    def test_compress_min_keep_default(self):
        assert config.get("COMPRESS_MIN_KEEP") == 5

    def test_compress_dedup_threshold_default(self):
        assert config.get("COMPRESS_DEDUP_THRESHOLD") == 0.9
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_compress.py -v`
Expected: FAIL — `config.get("COMPRESS_ENABLED")` returns `None`

- [ ] **Step 3: Add config keys to DEFAULTS**

In `server/config.py`, add to the `DEFAULTS` dict (after `"MAX_MESSAGES": 15,`):

```python
            "MAX_MESSAGES": 15,
            "COMPRESS_ENABLED": True,
            "COMPRESS_MAX_CHARS": 2000,
            "COMPRESS_RELEVANCE_THRESHOLD": 0.1,
            "COMPRESS_MIN_KEEP": 5,
            "COMPRESS_DEDUP_THRESHOLD": 0.9,
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_compress.py::TestConfig -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/config.py tests/test_compress.py
git commit -m "feat: add compression config keys"
```

---

### Task 2: Add helpers + Stage 1 (empty removal) + Stage 2 (dedup)

**Files:**
- Modify: `server/prompt.py` (add after `trim_messages`, before `messages_to_prompt`)
- Test: `tests/test_compress.py`

**Interfaces:**
- Consumes: nothing
- Produces: `compress_messages(messages)` — main entry point (stub for now, returns input)
- Produces: `_tokenize(text)` — returns `set[str]` of lowercase words
- Produces: `_jaccard(a, b)` — returns `float` similarity between two sets
- Produces: `_remove_empty(messages)` — returns filtered list
- Produces: `_dedup(messages, threshold)` — returns deduplicated list

- [ ] **Step 1: Write failing tests for helpers**

Append to `tests/test_compress.py`:

```python
from server.prompt import _tokenize, _jaccard, _remove_empty, _dedup


class TestTokenize:
    def test_basic(self):
        assert _tokenize("Hello World") == {"hello", "world"}

    def test_stopwords_removed(self):
        result = _tokenize("the quick brown fox is very fast")
        assert "the" not in result
        assert "is" not in result
        assert "very" not in result
        assert result == {"quick", "brown", "fox", "fast"}

    def test_empty_string(self):
        assert _tokenize("") == set()

    def test_punctuation(self):
        result = _tokenize("hello, world! how's it?")
        assert result == {"hello", "world", "how's", "it"}


class TestJaccard:
    def test_identical(self):
        assert _jaccard({"a", "b"}, {"a", "b"}) == 1.0

    def test_disjoint(self):
        assert _jaccard({"a"}, {"b"}) == 0.0

    def test_partial(self):
        assert _jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3)


class TestRemoveEmpty:
    def test_removes_empty_string(self):
        assert _remove_empty([{"role": "user", "content": ""}]) == []

    def test_removes_whitespace(self):
        assert _remove_empty([{"role": "user", "content": "   \n  "}]) == []

    def test_removes_none(self):
        assert _remove_empty([{"role": "user", "content": None}]) == []

    def test_keeps_nonempty(self):
        msgs = [{"role": "user", "content": "hello"}]
        assert _remove_empty(msgs) == msgs

    def test_mixed(self):
        msgs = [
            {"role": "user", "content": ""},
            {"role": "assistant", "content": "hi"},
            {"role": "user", "content": "  "},
            {"role": "assistant", "content": "bye"},
        ]
        result = _remove_empty(msgs)
        assert len(result) == 2
        assert result[0]["content"] == "hi"
        assert result[1]["content"] == "bye"


class TestDedup:
    def test_consecutive_duplicates_removed(self):
        msgs = [
            {"role": "assistant", "content": "error in module x"},
            {"role": "assistant", "content": "error in module x details"},
        ]
        result = _dedup(msgs, threshold=0.9)
        assert len(result) == 1

    def test_dissimilar_kept(self):
        msgs = [
            {"role": "assistant", "content": "error in module x"},
            {"role": "assistant", "content": "success in module y"},
        ]
        result = _dedup(msgs, threshold=0.9)
        assert len(result) == 2

    def test_non_consecutive_not_deduped(self):
        msgs = [
            {"role": "assistant", "content": "error in module x"},
            {"role": "user", "content": "fix it"},
            {"role": "assistant", "content": "error in module x"},
        ]
        result = _dedup(msgs, threshold=0.9)
        assert len(result) == 3
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_compress.py::TestTokenize tests/test_compress.py::TestJaccard tests/test_compress.py::TestRemoveEmpty tests/test_compress.py::TestDedup -v`
Expected: FAIL — `ImportError: cannot import name '_tokenize'`

- [ ] **Step 3: Implement helpers in `server/prompt.py`**

Add after `trim_messages` and before `messages_to_prompt`:

```python
_STOPWORDS = frozenset({
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "as", "into", "it", "its",
})


def _tokenize(text: str) -> set:
    """Lowercase word set with stopwords removed."""
    return {w for w in text.lower().split() if w not in _STOPWORDS}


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


def compress_messages(messages: list, enabled: bool = True,
                      max_chars: int = 2000, relevance_threshold: float = 0.1,
                      min_keep: int = 5, dedup_threshold: float = 0.9) -> list:
    """4-stage compression pipeline. Placeholder — stages 3-4 added in later tasks."""
    if not enabled or not messages:
        return messages

    result = _remove_empty(messages)
    result = _dedup(result, threshold=dedup_threshold)
    # Stage 3 and 4 added in Tasks 3-4
    return result
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_compress.py::TestTokenize tests/test_compress.py::TestJaccard tests/test_compress.py::TestRemoveEmpty tests/test_compress.py::TestDedup -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/prompt.py tests/test_compress.py
git commit -m "feat: add compression helpers, empty removal, and dedup stages"
```

---

### Task 3: Stage 3 (truncation) + Stage 4 (relevance scoring)

**Files:**
- Modify: `server/prompt.py` (add `_truncate`, `_relevance_filter`, update `compress_messages`)
- Test: `tests/test_compress.py`

**Interfaces:**
- Consumes: `_tokenize()`, `_jaccard()` from Task 2
- Produces: `_truncate(messages, max_chars)` — returns list with oversized messages truncated
- Produces: `_relevance_filter(messages, threshold, min_keep)` — returns filtered list
- Produces: `compress_messages()` — now fully functional 4-stage pipeline

- [ ] **Step 1: Write failing tests**

Append to `tests/test_compress.py`:

```python
from server.prompt import _truncate, _relevance_filter, compress_messages


class TestTruncate:
    def test_short_message_unchanged(self):
        msgs = [{"role": "assistant", "content": "short"}]
        assert _truncate(msgs, max_chars=2000) == msgs

    def test_long_message_truncated(self):
        long_text = "word " * 1000  # ~5000 chars
        msgs = [{"role": "assistant", "content": long_text}]
        result = _truncate(msgs, max_chars=2000)
        assert len(result[0]["content"]) < len(long_text)
        assert "... [truncated] ..." in result[0]["content"]

    def test_system_messages_not_truncated(self):
        long_text = "word " * 1000
        msgs = [{"role": "system", "content": long_text}]
        result = _truncate(msgs, max_chars=2000)
        assert result[0]["content"] == long_text

    def test_truncation_preserves_head_and_tail(self):
        long_text = "A" * 1600 + "MIDDLE" + "Z" * 1600
        msgs = [{"role": "assistant", "content": long_text}]
        result = _truncate(msgs, max_chars=2000)
        content = result[0]["content"]
        assert content.startswith("A" * 1600) or content[:10] == long_text[:10]
        assert content.endswith("Z" * 320) or content[-10:] == long_text[-10:]
        assert "... [truncated] ..." in content


class TestRelevanceFilter:
    def test_relevant_message_kept(self):
        msgs = [
            {"role": "user", "content": "fix the login bug in auth module"},
            {"role": "assistant", "content": "the auth module has a bug in login"},
        ]
        result = _relevance_filter(msgs, threshold=0.1, min_keep=5)
        assert len(result) == 2

    def test_irrelevant_message_dropped(self):
        msgs = [
            {"role": "user", "content": "fix the login bug in auth module"},
            {"role": "assistant", "content": "the database connection pooling timeout issue"},
            {"role": "assistant", "content": "the auth login flow needs correction"},
        ]
        result = _relevance_filter(msgs, threshold=0.1, min_keep=5)
        assert len(result) >= 2
        contents = [m["content"] for m in result]
        assert any("login" in c for c in contents)

    def test_system_messages_always_kept(self):
        msgs = [
            {"role": "system", "content": "you are a helpful assistant"},
            {"role": "assistant", "content": "completely unrelated topic about cooking recipes"},
            {"role": "user", "content": "fix the login bug"},
        ]
        result = _relevance_filter(msgs, threshold=0.9, min_keep=1)
        assert any(m["role"] == "system" for m in result)

    def test_min_keep_enforced(self):
        msgs = [
            {"role": "user", "content": "fix login"},
            {"role": "assistant", "content": "unrelated about cooking"},
            {"role": "assistant", "content": "unrelated about sports"},
            {"role": "assistant", "content": "unrelated about music"},
            {"role": "assistant", "content": "unrelated about weather"},
            {"role": "assistant", "content": "the auth login needs fixing"},
        ]
        result = _relevance_filter(msgs, threshold=0.9, min_keep=3)
        assert len(result) >= 3

    def test_no_user_message_skips_filtering(self):
        msgs = [
            {"role": "assistant", "content": "some context"},
            {"role": "assistant", "content": "more context"},
        ]
        result = _relevance_filter(msgs, threshold=0.1, min_keep=5)
        assert len(result) == 2


class TestCompressMessagesFull:
    def test_empty_input(self):
        assert compress_messages([]) == []

    def test_single_message(self):
        msgs = [{"role": "user", "content": "hello"}]
        assert compress_messages(msgs) == msgs

    def test_disabled_passthrough(self):
        msgs = [{"role": "user", "content": "hello"}]
        assert compress_messages(msgs, enabled=False) == msgs

    def test_full_pipeline(self):
        msgs = [
            {"role": "system", "content": "you are a coder"},
            {"role": "user", "content": ""},
            {"role": "assistant", "content": "error in module x"},
            {"role": "assistant", "content": "error in module x"},
            {"role": "user", "content": "fix the login auth bug"},
            {"role": "assistant", "content": "the login auth flow has issues in the module"},
        ]
        result = compress_messages(msgs)
        assert len(result) < len(msgs)
        assert any(m["role"] == "system" for m in result)
        assert any(m.get("content") == "fix the login auth bug" for m in result)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_compress.py::TestTruncate tests/test_compress.py::TestRelevanceFilter tests/test_compress.py::TestCompressMessagesFull -v`
Expected: FAIL — `ImportError: cannot import name '_truncate'`

- [ ] **Step 3: Implement Stage 3 and Stage 4 in `server/prompt.py`**

Add `_truncate` and `_relevance_filter` before `compress_messages`, then update `compress_messages` to wire all 4 stages:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_compress.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/prompt.py tests/test_compress.py
git commit -m "feat: add truncation and relevance filtering stages"
```

---

### Task 4: Wire into api.py + logging

**Files:**
- Modify: `server/api.py:20-21` (import), `server/api.py:151` (call site)
- Modify: `server/prompt.py` (add logging)

**Interfaces:**
- Consumes: `compress_messages()` from `server/prompt.py`
- Consumes: `config.get("COMPRESS_*")` from `server/config.py`
- Produces: compression log line per request

- [ ] **Step 1: Update import in `server/api.py`**

Change line 20 from:
```python
from .prompt import trim_messages
```
to:
```python
from .prompt import trim_messages, compress_messages
```

- [ ] **Step 2: Add compression call after trim_messages in `server/api.py`**

After line 151 (`messages = trim_messages(messages, max_messages=max_msgs)`), add:

```python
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
```

- [ ] **Step 3: Run existing tests to verify no regressions**

Run: `pytest tests/test_compress.py tests/test_router.py tests/test_model_config.py -v`
Expected: ALL PASS

- [ ] **Step 4: Commit**

```bash
git add server/api.py
git commit -m "feat: wire compression pipeline into chat completions endpoint"
```

---

### Task 5: Final validation

- [ ] **Step 1: Run full test suite**

Run: `pytest tests/ -v --ignore=tests/stress.py --ignore=tests/ratelimit.py`
Expected: ALL PASS

- [ ] **Step 2: Run the server and test manually**

```bash
python app.py
# In another terminal:
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Hello!"}]}'
```

Verify: response comes back, log shows no errors.

- [ ] **Step 3: Final commit (if any fixes needed)**

```bash
git add -A
git commit -m "fix: address issues from final validation"
```
