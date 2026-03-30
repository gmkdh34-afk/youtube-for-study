# src/extractor.py
import re
import argparse
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extract_video_id(url: str) -> str:
    """YouTube URL에서 영상 ID를 추출한다."""
    pattern = r"(?:v=|/v/|youtu\.be/|/embed/)([a-zA-Z0-9_-]{11})"
    match = re.search(pattern, url)
    if not match:
        raise ValueError(f"Could not extract video ID from URL: {url}")
    return match.group(1)


def extract_transcript(url: str) -> str:
    """YouTube 자막을 추출한다. 자막이 없으면 빈 문자열을 반환한다."""
    video_id = extract_video_id(url)
    try:
        transcript = YouTubeTranscriptApi().fetch(video_id)
        return " ".join(item.text for item in transcript)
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
