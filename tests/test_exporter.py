# tests/test_exporter.py
import os
import pytest
from unittest.mock import patch, MagicMock
from src.exporter import (
    export_markdown,
    export_pdf,
    export_notion,
    markdown_to_notion_blocks,
    safe_filename,
)

SAMPLE = "# Test Video\n\n## 제1장. 개요\n\n> ⚠️ **중요:** 핵심 내용\n\n- [ ] 학습 포인트"


def test_safe_filename_replaces_special_chars():
    result = safe_filename('Hello / World: Test "quote" <tag>')
    assert "/" not in result
    assert ":" not in result
    assert '"' not in result
    assert "<" not in result
    assert ">" not in result


def test_safe_filename_truncates_long_names():
    long_name = "a" * 200
    assert len(safe_filename(long_name)) <= 60


def test_export_markdown_creates_file(tmp_path):
    path = export_markdown(SAMPLE, "Test Video", output_dir=str(tmp_path))
    assert os.path.exists(path)
    assert path.endswith(".md")
    with open(path, encoding="utf-8") as f:
        assert f.read() == SAMPLE


def test_export_markdown_safe_filename(tmp_path):
    path = export_markdown(SAMPLE, "Test / Video: Title", output_dir=str(tmp_path))
    assert "/" not in os.path.basename(path)


def test_export_pdf_creates_file(tmp_path):
    mock_html_instance = MagicMock()
    with patch("src.exporter.markdown.markdown", return_value="<h1>Test</h1>"), \
         patch("src.exporter.HTML", return_value=mock_html_instance), \
         patch("src.exporter._HAS_WEASYPRINT", True):
        path = export_pdf(SAMPLE, "Test Video", output_dir=str(tmp_path))
    assert path.endswith(".pdf")
    mock_html_instance.write_pdf.assert_called_once_with(path)


def test_export_notion_creates_page():
    mock_notion = MagicMock()
    mock_notion.pages.create.return_value = {"id": "new-page-id", "url": "https://notion.so/test-abc123"}
    with patch("src.exporter.Client", return_value=mock_notion):
        result = export_notion(SAMPLE, "Test Video", "fake-key", "fake-page-id")
    assert result == "https://notion.so/test-abc123"
    mock_notion.pages.create.assert_called_once()


def test_markdown_to_notion_blocks_heading1():
    blocks = markdown_to_notion_blocks("# Hello")
    assert blocks[0]["type"] == "heading_1"
    assert blocks[0]["heading_1"]["rich_text"][0]["text"]["content"] == "Hello"


def test_markdown_to_notion_blocks_heading2():
    blocks = markdown_to_notion_blocks("## Section")
    assert blocks[0]["type"] == "heading_2"


def test_markdown_to_notion_blocks_callout():
    blocks = markdown_to_notion_blocks("> ⚠️ Important")
    assert blocks[0]["type"] == "callout"


def test_markdown_to_notion_blocks_todo():
    blocks = markdown_to_notion_blocks("- [ ] Study this")
    assert blocks[0]["type"] == "to_do"
    assert blocks[0]["to_do"]["checked"] is False
    assert blocks[0]["to_do"]["rich_text"][0]["text"]["content"] == "Study this"


def test_markdown_to_notion_blocks_paragraph():
    blocks = markdown_to_notion_blocks("Normal text")
    assert blocks[0]["type"] == "paragraph"
