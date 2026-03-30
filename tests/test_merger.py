import pytest
from src.merger import merge_texts, clean_text


def test_merge_combines_both_sources():
    result = merge_texts("subtitle text", "audio text")
    assert "subtitle text" in result
    assert "audio text" in result


def test_merge_only_subtitle_when_audio_empty():
    result = merge_texts("subtitle only", "")
    assert result == "subtitle only"


def test_merge_only_audio_when_subtitle_empty():
    result = merge_texts("", "audio only")
    assert result == "audio only"


def test_merge_raises_when_both_empty():
    with pytest.raises(ValueError, match="Both"):
        merge_texts("", "")


def test_clean_text_removes_extra_whitespace():
    result = clean_text("  hello   world  ")
    assert result == "hello world"


def test_clean_text_normalizes_newlines():
    result = clean_text("hello\n\nworld\n")
    assert result == "hello world"


def test_clean_text_normalizes_tabs():
    result = clean_text("hello\tworld")
    assert result == "hello world"
