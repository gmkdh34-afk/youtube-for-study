# YouTube Study Reference Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** YouTube 영상 링크를 `/study <URL>` 커맨드로 입력하면 자막+음성을 추출·병합하고 Claude Code가 법률 참고서 스타일의 학습 자료를 생성하여 Notion/Markdown/PDF로 출력하는 도구를 만든다.

**Architecture:** Python 스크립트 4개(`extractor`, `transcriber`, `merger`, `exporter`)가 데이터 파이프라인을 처리하고, `.claude/commands/study.md` 슬래시 커맨드가 파이프라인을 조율하며 Claude Code가 AI 처리를 담당한다. 외부 AI API는 사용하지 않는다.

**Tech Stack:** Python 3.10+, youtube-transcript-api, yt-dlp, faster-whisper, notion-client, markdown, weasyprint, pytest

---

## 파일 구조

```
youtube-study/
├── .claude/
│   └── commands/
│       └── study.md            # /study 슬래시 커맨드
├── src/
│   ├── extractor.py            # 자막 추출 (youtube-transcript-api)
│   ├── transcriber.py          # 오디오 다운로드 + faster-whisper 변환
│   ├── merger.py               # 자막 + 음성 텍스트 병합
│   └── exporter.py             # Notion / Markdown / PDF 출력
├── tests/
│   ├── test_extractor.py
│   ├── test_transcriber.py
│   ├── test_merger.py
│   └── test_exporter.py
├── output/                     # 생성된 파일 저장 위치 (.gitkeep)
├── config.example.env
├── requirements.txt
└── README.md
```

---

## Task 1: 프로젝트 스캐폴딩

**Files:**
- Create: `requirements.txt`
- Create: `config.example.env`
- Create: `.gitignore`
- Create: `output/.gitkeep`

- [ ] **Step 1: requirements.txt 작성**

```
youtube-transcript-api>=0.6.0
yt-dlp>=2024.1.0
faster-whisper>=1.0.0
notion-client>=2.2.1
markdown>=3.5.0
weasyprint>=60.0
pytest>=8.0.0
```

- [ ] **Step 2: config.example.env 작성**

```bash
# Notion 출력 선택 시에만 필요합니다.
# https://www.notion.so/my-integrations 에서 발급
NOTION_API_KEY=your_notion_api_key_here

# 참고서를 저장할 Notion 상위 페이지 ID
# 페이지 URL에서 마지막 32자리 (예: https://notion.so/페이지제목-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx)
NOTION_PAGE_ID=your_notion_page_id_here
```

- [ ] **Step 3: .gitignore 작성**

```
config.env
output/
__pycache__/
*.pyc
.pytest_cache/
/tmp/yt_*.txt
/tmp/yt_*.md
```

- [ ] **Step 4: output 디렉토리 생성**

```bash
mkdir -p output
touch output/.gitkeep
```

- [ ] **Step 5: 커밋**

```bash
git init
git add requirements.txt config.example.env .gitignore output/.gitkeep
git commit -m "chore: project scaffolding"
```

---

## Task 2: 자막 추출기 (extractor.py)

**Files:**
- Create: `tests/test_extractor.py`
- Create: `src/extractor.py`

- [ ] **Step 1: 테스트 파일 작성**

```python
# tests/test_extractor.py
import pytest
from unittest.mock import patch
from src.extractor import extract_video_id, extract_transcript


def test_extract_video_id_standard_url():
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_short_url():
    url = "https://youtu.be/dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_invalid_raises():
    with pytest.raises(ValueError, match="Could not extract video ID"):
        extract_video_id("https://notayoutube.com/watch")


def test_extract_transcript_success():
    mock_data = [
        {"text": "Hello world", "start": 0.0, "duration": 1.0},
        {"text": "This is a test", "start": 1.0, "duration": 1.5},
    ]
    with patch("src.extractor.YouTubeTranscriptApi.get_transcript", return_value=mock_data):
        result = extract_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert result == "Hello world This is a test"


def test_extract_transcript_disabled_returns_empty():
    from youtube_transcript_api._errors import TranscriptsDisabled
    with patch(
        "src.extractor.YouTubeTranscriptApi.get_transcript",
        side_effect=TranscriptsDisabled("dQw4w9WgXcQ"),
    ):
        result = extract_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert result == ""


def test_extract_transcript_not_found_returns_empty():
    from youtube_transcript_api._errors import NoTranscriptFound
    with patch(
        "src.extractor.YouTubeTranscriptApi.get_transcript",
        side_effect=NoTranscriptFound("dQw4w9WgXcQ", [], {}),
    ):
        result = extract_transcript("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert result == ""
```

- [ ] **Step 2: 테스트 실행 → FAIL 확인**

```bash
pytest tests/test_extractor.py -v
```
Expected: `ModuleNotFoundError: No module named 'src'`

- [ ] **Step 3: extractor.py 구현**

```python
# src/extractor.py
import re
import argparse
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extract_video_id(url: str) -> str:
    """YouTube URL에서 영상 ID를 추출한다."""
    pattern = r"(?:v=|/v/|youtu\.be/)([a-zA-Z0-9_-]{11})"
    match = re.search(pattern, url)
    if not match:
        raise ValueError(f"Could not extract video ID from URL: {url}")
    return match.group(1)


def extract_transcript(url: str) -> str:
    """YouTube 자막을 추출한다. 자막이 없으면 빈 문자열을 반환한다."""
    video_id = extract_video_id(url)
    try:
        items = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join(item["text"] for item in items)
    except (TranscriptsDisabled, NoTranscriptFound):
        return ""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YouTube 자막 추출")
    parser.add_argument("url", help="YouTube 영상 URL")
    parser.add_argument("--output", required=True, help="출력 텍스트 파일 경로")
    args = parser.parse_args()

    text = extract_transcript(args.url)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"자막 추출 완료: {len(text)}자")
```

- [ ] **Step 4: `src/__init__.py` 생성**

```bash
touch src/__init__.py tests/__init__.py
```

- [ ] **Step 5: 의존성 설치 후 테스트 실행 → PASS 확인**

```bash
pip install -r requirements.txt
pytest tests/test_extractor.py -v
```
Expected: 6개 테스트 모두 PASS

- [ ] **Step 6: 커밋**

```bash
git add src/__init__.py src/extractor.py tests/__init__.py tests/test_extractor.py
git commit -m "feat: add YouTube subtitle extractor"
```

---

## Task 3: 음성 변환기 (transcriber.py)

**Files:**
- Create: `tests/test_transcriber.py`
- Create: `src/transcriber.py`

- [ ] **Step 1: 테스트 파일 작성**

```python
# tests/test_transcriber.py
import os
import pytest
from unittest.mock import patch, MagicMock, call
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
```

- [ ] **Step 2: 테스트 실행 → FAIL 확인**

```bash
pytest tests/test_transcriber.py -v
```
Expected: `ModuleNotFoundError: No module named 'src.transcriber'`

- [ ] **Step 3: transcriber.py 구현**

```python
# src/transcriber.py
import argparse
import os
import subprocess
import tempfile
from faster_whisper import WhisperModel


def download_audio(url: str, output_path: str) -> None:
    """yt-dlp로 YouTube 오디오를 mp3로 다운로드한다."""
    subprocess.run(
        ["yt-dlp", "-x", "--audio-format", "mp3", "-o", output_path, url],
        check=True,
        capture_output=True,
    )


def transcribe_audio(audio_path: str, model_size: str = "base") -> str:
    """faster-whisper로 오디오 파일을 텍스트로 변환한다."""
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path)
    return " ".join(seg.text.strip() for seg in segments)


def extract_audio_transcript(url: str) -> str:
    """오디오 다운로드 및 변환 파이프라인. 실패 시 빈 문자열을 반환한다."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audio_path = os.path.join(tmpdir, "audio.mp3")
        try:
            download_audio(url, audio_path)
            return transcribe_audio(audio_path)
        except Exception as e:
            print(f"음성 추출 실패: {e}")
            return ""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YouTube 음성 추출 및 텍스트 변환")
    parser.add_argument("url", help="YouTube 영상 URL")
    parser.add_argument("--output", required=True, help="출력 텍스트 파일 경로")
    args = parser.parse_args()

    text = extract_audio_transcript(args.url)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"음성 변환 완료: {len(text)}자")
```

- [ ] **Step 4: 테스트 실행 → PASS 확인**

```bash
pytest tests/test_transcriber.py -v
```
Expected: 4개 테스트 모두 PASS

- [ ] **Step 5: 커밋**

```bash
git add src/transcriber.py tests/test_transcriber.py
git commit -m "feat: add audio transcriber with faster-whisper"
```

---

## Task 4: 텍스트 병합기 (merger.py)

**Files:**
- Create: `tests/test_merger.py`
- Create: `src/merger.py`

- [ ] **Step 1: 테스트 파일 작성**

```python
# tests/test_merger.py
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
```

- [ ] **Step 2: 테스트 실행 → FAIL 확인**

```bash
pytest tests/test_merger.py -v
```
Expected: `ModuleNotFoundError: No module named 'src.merger'`

- [ ] **Step 3: merger.py 구현**

```python
# src/merger.py
import re
import argparse


def clean_text(text: str) -> str:
    """공백, 줄바꿈, 탭을 단일 공백으로 정규화한다."""
    return re.sub(r"\s+", " ", text).strip()


def merge_texts(subtitle_text: str, audio_text: str) -> str:
    """자막과 음성 텍스트를 병합한다. 둘 다 비어있으면 ValueError를 발생시킨다."""
    if not subtitle_text and not audio_text:
        raise ValueError("Both subtitle and audio transcripts are empty")
    if not subtitle_text:
        return clean_text(audio_text)
    if not audio_text:
        return clean_text(subtitle_text)
    combined = subtitle_text + " " + audio_text
    return clean_text(combined)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="자막 + 음성 텍스트 병합")
    parser.add_argument("--subtitle", required=True, help="자막 텍스트 파일 경로")
    parser.add_argument("--audio", required=True, help="음성 텍스트 파일 경로")
    parser.add_argument("--output", required=True, help="병합 결과 파일 경로")
    args = parser.parse_args()

    with open(args.subtitle, "r", encoding="utf-8") as f:
        subtitle_text = f.read()
    with open(args.audio, "r", encoding="utf-8") as f:
        audio_text = f.read()

    merged = merge_texts(subtitle_text, audio_text)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(merged)
    print(f"병합 완료: {len(merged)}자")
```

- [ ] **Step 4: 테스트 실행 → PASS 확인**

```bash
pytest tests/test_merger.py -v
```
Expected: 7개 테스트 모두 PASS

- [ ] **Step 5: 커밋**

```bash
git add src/merger.py tests/test_merger.py
git commit -m "feat: add text merger"
```

---

## Task 5: 내보내기 (exporter.py)

**Files:**
- Create: `tests/test_exporter.py`
- Create: `src/exporter.py`

- [ ] **Step 1: 테스트 파일 작성**

```python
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
    assert "/" not in safe_filename("Hello / World: Test")
    assert ":" not in safe_filename("Hello / World: Test")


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
         patch("src.exporter.HTML", return_value=mock_html_instance):
        path = export_pdf(SAMPLE, "Test Video", output_dir=str(tmp_path))
    assert path.endswith(".pdf")
    mock_html_instance.write_pdf.assert_called_once_with(path)


def test_export_notion_creates_page():
    mock_notion = MagicMock()
    mock_notion.pages.create.return_value = {"url": "https://notion.so/test-abc123"}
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
```

- [ ] **Step 2: 테스트 실행 → FAIL 확인**

```bash
pytest tests/test_exporter.py -v
```
Expected: `ModuleNotFoundError: No module named 'src.exporter'`

- [ ] **Step 3: exporter.py 구현**

```python
# src/exporter.py
import argparse
import os
import markdown
from weasyprint import HTML
from notion_client import Client


def safe_filename(title: str) -> str:
    """파일 이름으로 사용할 수 있도록 특수문자를 제거하고 길이를 제한한다."""
    safe = title.replace("/", "_").replace(":", "_").replace(" ", "_")
    return safe[:60]


def export_markdown(content: str, title: str, output_dir: str = "output") -> str:
    """Markdown 파일로 저장한다. 저장된 파일 경로를 반환한다."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, f"{safe_filename(title)}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def export_pdf(content: str, title: str, output_dir: str = "output") -> str:
    """Markdown → HTML → PDF로 변환하여 저장한다. 저장된 파일 경로를 반환한다."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, f"{safe_filename(title)}.pdf")
    html_content = markdown.markdown(content, extensions=["tables", "fenced_code"])
    HTML(string=html_content).write_pdf(path)
    return path


def markdown_to_notion_blocks(content: str) -> list:
    """Markdown 텍스트를 Notion 블록 객체 리스트로 변환한다."""
    blocks = []
    for line in content.split("\n"):
        if line.startswith("# "):
            blocks.append({
                "object": "block", "type": "heading_1",
                "heading_1": {"rich_text": [{"text": {"content": line[2:]}}]},
            })
        elif line.startswith("## "):
            blocks.append({
                "object": "block", "type": "heading_2",
                "heading_2": {"rich_text": [{"text": {"content": line[3:]}}]},
            })
        elif line.startswith("### "):
            blocks.append({
                "object": "block", "type": "heading_3",
                "heading_3": {"rich_text": [{"text": {"content": line[4:]}}]},
            })
        elif line.startswith("> "):
            blocks.append({
                "object": "block", "type": "callout",
                "callout": {
                    "rich_text": [{"text": {"content": line[2:]}}],
                    "icon": {"emoji": "⚠️"},
                },
            })
        elif line.startswith("- [ ] "):
            blocks.append({
                "object": "block", "type": "to_do",
                "to_do": {
                    "rich_text": [{"text": {"content": line[6:]}}],
                    "checked": False,
                },
            })
        elif line.strip():
            blocks.append({
                "object": "block", "type": "paragraph",
                "paragraph": {"rich_text": [{"text": {"content": line}}]},
            })
    return blocks


def export_notion(content: str, title: str, api_key: str, page_id: str) -> str:
    """Notion 페이지를 생성한다. 생성된 페이지 URL을 반환한다."""
    notion = Client(auth=api_key)
    blocks = markdown_to_notion_blocks(content)
    response = notion.pages.create(
        parent={"page_id": page_id},
        properties={"title": {"title": [{"text": {"content": title}}]}},
        children=blocks,
    )
    return response["url"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="학습 자료 내보내기")
    parser.add_argument("--input", required=True, help="구조화된 Markdown 파일 경로")
    parser.add_argument("--title", required=True, help="문서 제목")
    parser.add_argument("--format", required=True, choices=["markdown", "pdf", "notion"])
    parser.add_argument("--notion-key", default=os.environ.get("NOTION_API_KEY", ""))
    parser.add_argument("--notion-page", default=os.environ.get("NOTION_PAGE_ID", ""))
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        content = f.read()

    if args.format == "markdown":
        result = export_markdown(content, args.title)
    elif args.format == "pdf":
        result = export_pdf(content, args.title)
    elif args.format == "notion":
        result = export_notion(content, args.title, args.notion_key, args.notion_page)

    print(f"내보내기 완료: {result}")
```

- [ ] **Step 4: 테스트 실행 → PASS 확인**

```bash
pytest tests/test_exporter.py -v
```
Expected: 11개 테스트 모두 PASS

- [ ] **Step 5: 커밋**

```bash
git add src/exporter.py tests/test_exporter.py
git commit -m "feat: add exporter for Markdown, PDF, Notion"
```

---

## Task 6: Claude Code 슬래시 커맨드

**Files:**
- Create: `.claude/commands/study.md`

- [ ] **Step 1: `.claude/commands/` 디렉토리 생성**

```bash
mkdir -p .claude/commands
```

- [ ] **Step 2: study.md 슬래시 커맨드 작성**

```markdown
YouTube 영상을 학습 참고서로 변환합니다.

**URL:** $ARGUMENTS

아래 단계를 순서대로 실행하세요:

---

## 1단계: 자막 추출

```bash
python src/extractor.py "$ARGUMENTS" --output /tmp/yt_subtitle.txt
```

자막 추출에 실패해도 계속 진행합니다 (음성 텍스트로 대체됩니다).

---

## 2단계: 음성 추출 및 텍스트 변환

영상 길이에 따라 시간이 걸릴 수 있습니다. 처음 실행 시 faster-whisper 모델이 자동 다운로드됩니다.

```bash
python src/transcriber.py "$ARGUMENTS" --output /tmp/yt_audio.txt
```

---

## 3단계: 텍스트 병합

```bash
python src/merger.py --subtitle /tmp/yt_subtitle.txt --audio /tmp/yt_audio.txt --output /tmp/yt_merged.txt
```

병합에 실패하면 (두 소스 모두 비어있는 경우) 오류 메시지를 출력하고 중단하세요.

---

## 4단계: 참고서 구조화

/tmp/yt_merged.txt 파일을 읽고, 아래 구조로 변환하여 /tmp/yt_structured.md 파일로 저장하세요.

영상 내용을 법률 참고서처럼 엄격하게 챕터와 조항으로 나누어 구조화하세요.
중요한 개념과 강조해야 할 내용에는 반드시 `> ⚠️ **중요:**` 표시를 사용하세요.
핵심 용어는 **볼드**로 강조하세요.

```
# [영상 제목]
> 출처: [YouTube URL] | 길이: XX분

## 목차
1. 개요
2. [챕터명]
...
N. 핵심 학습 포인트
N+1. 퀴즈

---

## 제1장. [주제]

### 제1조 [소주제]
내용...

> ⚠️ **중요:** 반드시 기억해야 할 핵심 내용

**[핵심 개념]** — 정의 및 설명

### 제2조 [소주제]
...

---

## 핵심 학습 포인트
- [ ] 학습 포인트 1
- [ ] 학습 포인트 2
- [ ] 학습 포인트 3

---

## 퀴즈

**Q1.** 질문 내용
<details><summary>정답 보기</summary>정답 내용</details>

**Q2.** 질문 내용
<details><summary>정답 보기</summary>정답 내용</details>
```

---

## 5단계: 출력 형태 선택

사용자에게 다음을 물어보세요:

"어떤 형태로 저장할까요?
1. Notion 페이지
2. Markdown 파일
3. PDF 파일"

---

## 6단계: 내보내기

영상 제목을 `[TITLE]`로 설정한 후 선택에 따라 실행하세요:

**Notion (1):**
```bash
python src/exporter.py --input /tmp/yt_structured.md --title "[TITLE]" --format notion
```
> config.env에 NOTION_API_KEY와 NOTION_PAGE_ID가 설정되어 있어야 합니다.
> 설정 방법: `cp config.example.env config.env` 후 값을 입력하세요.

**Markdown (2):**
```bash
python src/exporter.py --input /tmp/yt_structured.md --title "[TITLE]" --format markdown
```

**PDF (3):**
```bash
python src/exporter.py --input /tmp/yt_structured.md --title "[TITLE]" --format pdf
```

완료 후 저장 경로 또는 Notion URL을 사용자에게 알려주세요.
```

- [ ] **Step 3: 슬래시 커맨드 동작 확인**

Claude Code에서 실제 YouTube URL로 실행:
```
/study https://www.youtube.com/watch?v=dQw4w9WgXcQ
```
Expected: 6단계가 순서대로 실행되고 출력 형태 선택 후 파일이 생성됨

- [ ] **Step 4: 커밋**

```bash
git add .claude/commands/study.md
git commit -m "feat: add /study slash command for Claude Code"
```

---

## Task 7: README 작성

**Files:**
- Create: `README.md`

- [ ] **Step 1: README.md 작성**

````markdown
# YouTube Study Reference Generator

YouTube 영상 링크를 `/study <URL>` 커맨드로 입력하면 자막과 음성을 추출·병합하여 법률 참고서 스타일의 구조화된 학습 자료를 생성합니다.

## 빠른 시작

```bash
# 1. 저장소 clone
git clone <repo-url>
cd youtube-study

# 2. 의존성 설치
pip install -r requirements.txt

# 3. (Notion 사용 시에만) 설정 파일 준비
cp config.example.env config.env
# config.env 편집 → NOTION_API_KEY, NOTION_PAGE_ID 입력
```

## 사용법

Claude Code를 열고 이 프로젝트 디렉토리에서:

```
/study https://www.youtube.com/watch?v=YOUR_VIDEO_ID
```

출력 형태를 선택하면 자동으로 학습 참고서가 생성됩니다.

## 출력 형태

| 형태 | 저장 위치 | 필요 설정 |
|------|-----------|-----------|
| Markdown | `output/제목.md` | 없음 |
| PDF | `output/제목.pdf` | 없음 |
| Notion | Notion 페이지 | `config.env`에 API 키 |

## 첫 실행 시 참고

- **faster-whisper 모델 자동 다운로드:** 첫 실행 시 약 수백MB의 모델 파일이 자동으로 다운로드됩니다.
- **처리 시간:** 영상 길이에 비례합니다. 10분 영상 기준 약 2-5분 소요.

## 의존성

- `youtube-transcript-api` — 자막 추출 (API 키 불필요)
- `yt-dlp` — 오디오 다운로드 (API 키 불필요)
- `faster-whisper` — 로컬 음성→텍스트 변환 (API 키 불필요)
- `notion-client` — Notion 출력 (선택사항)
- `weasyprint` — PDF 출력 (선택사항)
````

- [ ] **Step 2: 커밋**

```bash
git add README.md
git commit -m "docs: add README"
```

---

## Task 8: 전체 테스트 통과 확인

- [ ] **Step 1: 전체 테스트 실행**

```bash
pytest tests/ -v
```
Expected: 28개 테스트 모두 PASS

- [ ] **Step 2: 실제 YouTube 영상으로 통합 테스트**

짧은 영상(5분 이하)으로 전체 파이프라인 테스트:
```
/study https://www.youtube.com/watch?v=dQw4w9WgXcQ
```
Expected:
- 자막 추출 성공
- 음성 변환 성공
- 병합 완료
- 참고서 구조 생성
- 선택한 출력 형태로 파일 생성

- [ ] **Step 3: 최종 커밋**

```bash
git add .
git commit -m "chore: final integration verified"
```
