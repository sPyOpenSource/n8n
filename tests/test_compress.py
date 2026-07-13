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
