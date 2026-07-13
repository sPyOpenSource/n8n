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
        assert result == {"hello", "world", "how's"}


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


class TestDedup:
    def test_consecutive_duplicates_removed(self):
        msgs = [
            {"role": "assistant", "content": "error in module x"},
            {"role": "assistant", "content": "error in module x details"},
        ]
        result = _dedup(msgs, threshold=0.7)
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
