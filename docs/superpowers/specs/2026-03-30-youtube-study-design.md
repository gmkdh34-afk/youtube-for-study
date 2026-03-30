# YouTube Study Reference Generator — Design Spec

**Date:** 2026-03-30 **Status:** Approved

---

## 개요

YouTube 영상 링크를 입력하면 자막과 음성을 추출·병합하여, 법률 참고서 스타일의 구조화된 학습 자료를 생성하고 사용자가 선택한 형태(Notion / Markdown / PDF)로 출력하는 도구.

Claude Code 슬래시 커맨드(`/study`)로 실행되며, Claude Code 자체가 AI 처리를 담당한다. 다른 사용자가 GitHub에서 clone 후 최소 설정으로 바로 사용할 수 있도록 설계한다.

---

## 전체 아키텍처

```
[사용자] /study <YouTube URL>
          ↓
[1. 수집]
  - youtube-transcript-api → 자막 텍스트 (API 키 불필요)
  - yt-dlp → 오디오 파일 다운로드 (API 키 불필요)
  - faster-whisper → 음성→텍스트 변환 (로컬 실행, API 키 불필요)
          ↓
[2. 병합]
  - 자막 텍스트 + 음성 텍스트 합산
  - 중복 제거 및 정제 → 완전한 원문 텍스트
          ↓
[3. 구조화]
  - Claude Code가 원문을 읽고 법률 참고서 스타일로 구조화
          ↓
[4. 출력 선택]
  - Notion 페이지 생성 (NOTION_API_KEY 필요)
  - Markdown 파일 저장 (output/ 폴더)
  - PDF 파일 저장 (output/ 폴더)
```

---

## 프로젝트 구조

```
youtube-study/
├── .claude/
│   └── commands/
│       └── study.md            # /study 슬래시 커맨드 정의
├── src/
│   ├── extractor.py            # 자막 추출 (youtube-transcript-api)
│   ├── transcriber.py          # 오디오 다운로드 + faster-whisper 변환
│   ├── merger.py               # 자막 + 음성 텍스트 병합 및 정제
│   └── exporter.py             # Notion / Markdown / PDF 출력
├── output/                     # 생성된 파일 저장 위치
├── config.example.env          # 설정 예시
├── requirements.txt
└── README.md
```

---

## 슬래시 커맨드 흐름

`/study <URL>` 실행 시 Claude Code가 다음 순서로 진행:

1. `src/extractor.py <URL>` 실행 → 자막 텍스트 반환
2. `src/transcriber.py <URL>` 실행 → 음성 텍스트 반환
3. `src/merger.py` 실행 → 병합된 원문 텍스트 반환
4. Claude Code가 원문을 읽고 참고서 구조로 변환
5. 출력 형태 선택 요청 (Notion / Markdown / PDF)
6. `src/exporter.py` 실행 → 선택한 형태로 저장

---

## 참고서 구조

```
# [영상 제목]
> 출처: [YouTube URL] | 길이: XX분

## 목차
1. 개요
2. 본문 (챕터별)
3. 핵심 학습 포인트
4. 퀴즈

## 제1장. [주제]
### 1.1 [소주제]
내용...

> ⚠️ **중요:** 강조할 내용

**[핵심 개념]** — 정의 및 설명

## 핵심 학습 포인트
- [ ] 포인트 1
- [ ] 포인트 2

## 퀴즈
**Q1.** 질문...
<details><summary>정답 보기</summary>정답 내용</details>
```

---

## 출력 옵션

| 출력 형태 | 필요 설정 | 저장 위치 |
| --- | --- | --- |
| Notion | `NOTION_API_KEY`, `NOTION_PAGE_ID` | Notion 페이지 |
| Markdown | 없음 | `output/<제목>.md` |
| PDF | 없음 | `output/<제목>.pdf` |

---

## 초기 설정 (사용자)

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. 설정 파일 복사
cp config.example.env config.env

# 3. config.env 편집 (Notion 사용 시에만 API 키 입력)
# NOTION_API_KEY=...
# NOTION_PAGE_ID=...
```

---

## 의존성

```
youtube-transcript-api   # 자막 추출
yt-dlp                   # 오디오 다운로드
faster-whisper           # 로컬 음성→텍스트
notion-client            # Notion 출력 (선택사항)
weasyprint               # PDF 출력 (Markdown→HTML→PDF, 선택사항)
```

---

## 제약 및 고려사항

- 자막이 없고 음성 추출도 실패한 경우 에러 메시지 출력
- faster-whisper 모델 초기 다운로드 필요 (\~수백MB, 1회)
- Notion 출력 미사용 시 `NOTION_API_KEY` 불필요
- 오디오 파일은 변환 후 임시 파일 삭제