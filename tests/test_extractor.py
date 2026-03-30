import pytest
from unittest.mock import patch, MagicMock
from src.extractor import extract_video_id, extract_transcript


def test_extract_video_id_standard_url():
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_short_url():
    url = "https://youtu.be/dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_embed_url():
    url = "https://www.youtube.com/embed/dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_invalid_raises():
    with pytest.raises(ValueError, match="Could not extract video ID"):
        extract_video_id("https://notayoutube.com/watch")


def test_extract_transcript_success():
    mock_item1 = MagicMock()
    mock_item1.text = "Hello world"
    mock_item2 = MagicMock()
    mock_item2.text = "This is a test"

    with patch("src.extractor.YouTubeTranscriptApi") as mock_api_class:
        mock_api_instance = MagicMock()
        mock_api_class.return_value = mock_api_instance
        mock_api_instance.fetch.return_value = [mock_item1, mock_item2]
        result = extract_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert result == "Hello world This is a test"


def test_extract_transcript_disabled_returns_empty():
    from youtube_transcript_api._errors import TranscriptsDisabled

    with patch("src.extractor.YouTubeTranscriptApi") as mock_api_class:
        mock_api_instance = MagicMock()
        mock_api_class.return_value = mock_api_instance
        mock_api_instance.fetch.side_effect = TranscriptsDisabled("dQw4w9WgXcQ")
        result = extract_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert result == ""


def test_extract_transcript_not_found_returns_empty():
    from youtube_transcript_api._errors import NoTranscriptFound

    with patch("src.extractor.YouTubeTranscriptApi") as mock_api_class:
        mock_api_instance = MagicMock()
        mock_api_class.return_value = mock_api_instance
        mock_api_instance.fetch.side_effect = NoTranscriptFound("dQw4w9WgXcQ", [], {})
        result = extract_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert result == ""
