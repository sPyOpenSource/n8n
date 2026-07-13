# Design Spec: Inbound Token Compression
Date: 2026-07-13
Status: Approved

## Goal
Reduce token usage on inbound messages before they reach providers by compressing unrelated, redundant, and verbose content in the messages array.

## Scope
- **Target:** Messages array in `POST /v1/chat/completions` requests.
- **Approach:** Rule-based structural + keyword relevance scoring (no external model required).
- **Constraints:** Zero added latency, no new dependencies, always-on by default.

## Architecture

### Pipeline

`compress_messages()` runs after `trim_messages()` in `server/api.py`. Four stages applied in order:

```
Input messages
  → Stage 1: Remove empty/whitespace-only messages
  → Stage 2: Dedup near-identical messages (keep last occurrence)
  → Stage 3: Truncate oversized tool results
  → Stage 4: Keyword-relevance scoring + drop low-relevance messages
Output messages
```

### Stage 1: Empty Removal
Drop any message where `content` is empty, null, or only whitespace. These add tokens without value.

### Stage 2: Deduplication
For consecutive messages with the same `role`, compute Jaccard similarity between their word sets:
```
similarity = |intersection| / |union|
```
If similarity > `COMPRESS_DEDUP_THRESHOLD`, remove the earlier duplicate. Keep only the last occurrence.

### Stage 3: Truncation
If a tool or assistant message exceeds `COMPRESS_MAX_CHARS` characters, truncate to:
- First 80% of character limit
- `... [truncated] ...` marker
- Last 20% of character limit

This preserves the opening context and any trailing error/result while removing the bulk.

### Stage 4: Relevance Scoring
1. Extract keywords from the latest user message: tokenize to lowercase words, remove hardcoded stopwords (~20 common English words).
2. Score each non-system message using Jaccard similarity between its word set and the user's keyword set.
3. Drop messages scoring below `COMPRESS_RELEVANCE_THRESHOLD`.
4. Always keep the last `COMPRESS_MIN_KEEP` messages regardless of score.
5. Always keep all system messages.

### Safety Guarantees
- Never returns an empty message array.
- If all non-system messages are filtered, returns system messages + the latest user message.
- If no user message exists in the array, stages 1-3 run but stage 4 is skipped.

## Configuration

| Key | Default | Type | Meaning |
|-----|---------|------|---------|
| `COMPRESS_ENABLED` | `true` | bool | Master toggle |
| `COMPRESS_MAX_CHARS` | `2000` | int | Truncation threshold per message |
| `COMPRESS_RELEVANCE_THRESHOLD` | `0.1` | float | Minimum keyword overlap to keep |
| `COMPRESS_MIN_KEEP` | `5` | int | Always keep last N messages |
| `COMPRESS_DEDUP_THRESHOLD` | `0.9` | float | Jaccard similarity for dedup |

All configurable via environment variables (highest priority) or JSON config file.

## Integration

### `server/api.py`
After line 151 (`trim_messages`), add:
```python
messages = compress_messages(messages)
```

### `server/prompt.py`
Add `compress_messages()` function with the 4-stage pipeline. Keep existing `trim_messages()` and `messages_to_prompt()` unchanged.

### `server/config.py`
Add 5 new keys to `DEFAULTS` dict.

## Files Changed

| File | Change |
|------|--------|
| `server/prompt.py` | Add `compress_messages()` + helpers |
| `server/config.py` | Add 5 config keys |
| `server/api.py` | Add 1 line after `trim_messages()` |

## Files Created

| File | Purpose |
|------|---------|
| `tests/test_compress.py` | Unit tests for each compression stage |

## Files Unchanged
All providers, router, schemas, token tracker, existing tests.

## Testing

### Unit Tests (`tests/test_compress.py`)
- **Stage 1:** Empty messages removed, non-empty preserved.
- **Stage 2:** Duplicate messages collapsed, dissimilar kept.
- **Stage 3:** Large messages truncated, small messages untouched.
- **Stage 4:** Relevant messages kept, irrelevant dropped, system messages always preserved, min-keep enforced.
- **Edge cases:** No user message → skip stage 4. Single message → pass through. All filtered → fallback to system + latest user. Disabled → return input unchanged.

### Logging
When verbose logging is enabled, log compression ratio per request:
```
[compress] 12 messages → 7 (42% reduction)
```

## Trade-offs
- **Pros:** Zero latency overhead, no external dependencies, deterministic, configurable.
- **Cons:** Keyword matching misses semantic similarity (e.g. "error handling" vs "exception management"). Acceptable for v1; can upgrade to embedding-based scoring later.
