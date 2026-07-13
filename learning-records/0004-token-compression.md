# 0004: Token Compression Pipeline

## Context

Built a 4-stage inbound compression pipeline that runs after the sliding window trim. This is the second layer of token reduction — the sliding window drops old messages by count, the compression pipeline drops them by relevance and structure.

## Key Insight

**Compression operates at three levels, each a different trade-off.**

1. **Structural** (fast, free) — remove empty messages, dedup near-duplicates, truncate oversized content. Deterministic, no dependencies.
2. **Relevance** (fast, free) — score each message against the current user request using keyword overlap. Drop low-scoring messages. Crude but effective.
3. **Semantic** (slower, costs tokens) — use an LLM or embeddings to understand meaning. Best quality but adds latency and cost.

Your server does levels 1 and 2. External tools like RTK and Caveman do level 3 (client-side).

## Implementation

- `server/prompt.py`: `_remove_empty()`, `_dedup()`, `_truncate()`, `_relevance_filter()`, `compress_messages()`
- `server/config.py`: 5 new config keys (`COMPRESS_*`)
- `server/api.py`: One call site after `trim_messages()`

## Trade-offs

- **Pros:** Zero latency overhead, no new dependencies, always-on by default, configurable per-deployment
- **Cons:** Keyword matching misses semantic similarity (e.g. "error handling" vs "exception management"). Acceptable for v1.

## Related

- Design spec: `docs/superpowers/specs/2026-07-13-token-compression-design.md`
- Lesson: `lessons/0004-token-compression.html`
- Implementation plan: `docs/superpowers/plans/2026-07-13-token-compression-plan.md`
