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
