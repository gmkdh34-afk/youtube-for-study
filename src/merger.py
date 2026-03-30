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
