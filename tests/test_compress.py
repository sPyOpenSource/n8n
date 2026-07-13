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
