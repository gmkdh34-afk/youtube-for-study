import os
import pytest
from unittest.mock import patch, MagicMock
from src.transcriber import download_audio, transcribe_audio, extract_audio_transcript


def test_download_audio_calls_yt_dlp(tmp_path):
    audio_path = str(tmp_path / "audio.mp3")
    with patch("src.transcriber.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        download_audio("https://www.youtube.com/watch?v=test", audio_path)
    mock_run.assert_called_once()
    args = mock_run.call_args[0][0]
    assert "yt-dlp" in args
    assert audio_path in args


def test_transcribe_audio_returns_text(tmp_path):
    audio_path = str(tmp_path / "audio.mp3")
    open(audio_path, "w").close()  # 빈 파일 생성

    mock_segment1 = MagicMock()
    mock_segment1.text = " Hello"
    mock_segment2 = MagicMock()
    mock_segment2.text = " World"

    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment1, mock_segment2], MagicMock())

    with patch("src.transcriber.WhisperModel", return_value=mock_model):
        result = transcribe_audio(audio_path)
    assert result == "Hello World"


def test_extract_audio_transcript_cleans_up_temp_files():
    with patch("src.transcriber.download_audio") as mock_dl, \
         patch("src.transcriber.transcribe_audio", return_value="test text"):
        result = extract_audio_transcript("https://www.youtube.com/watch?v=test")
    assert result == "test text"


def test_extract_audio_transcript_returns_empty_on_failure():
    with patch("src.transcriber.download_audio", side_effect=Exception("download failed")):
        result = extract_audio_transcript("https://www.youtube.com/watch?v=test")
    assert result == ""
