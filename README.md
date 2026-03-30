# YouTube Study Reference Generator

YouTube 영상 링크 하나로 **법률 참고서 스타일**의 구조화된 학습 자료를 자동 생성합니다.
자막과 음성을 모두 추출·병합하여 완성도 높은 원문을 만들고, Claude Code AI가 챕터·조항 구조, 강조 표시, 퀴즈까지 갖춘 참고서로 변환합니다.

**출력 형태는 Notion / Markdown / PDF 중 선택** 가능하며, 외부 AI API 없이 로컬에서 동작합니다.

---

## 빠른 설치 (원클릭)

```bash
git clone https://github.com/gmkdh34-afk/youtube-study.git
cd youtube-study
bash install.sh
```

설치 스크립트가 Python 버전, 시스템 의존성(macOS pango), 패키지를 자동으로 처리합니다.

---

## 사용법

Claude Code를 이 프로젝트 디렉토리에서 열고:

```
/study https://www.youtube.com/watch?v=YOUR_VIDEO_ID
```

이후 Claude Code가 단계별로 안내합니다:

1. YouTube 자막 추출
2. 오디오 다운로드 및 음성→텍스트 변환 (faster-whisper, 로컬)
3. 자막 + 음성 텍스트 병합
4. 법률 참고서 스타일로 구조화
5. 출력 형태 선택 → 저장

---

## 출력 예시

```
# 딥러닝 기초 강의
> 출처: https://youtube.com/... | 길이: 45분

## 목차
1. 개요
2. 신경망의 구조
3. 역전파 알고리즘
4. 핵심 학습 포인트
5. 퀴즈

---

## 제1장. 신경망의 구조

### 제1조 퍼셉트론의 정의
퍼셉트론은 입력값에 가중치를 곱하고...

> ⚠️ **중요:** 활성화 함수 없이는 비선형 문제를 풀 수 없다.

**[가중치(Weight)]** — 입력 신호의 중요도를 결정하는 매개변수

---

## 핵심 학습 포인트
- [ ] 퍼셉트론과 다층 신경망의 차이를 설명할 수 있다
- [ ] 역전파 알고리즘의 동작 원리를 이해한다

---

## 퀴즈

**Q1.** 활성화 함수가 필요한 이유는?
<details><summary>정답 보기</summary>비선형성을 도입하여 복잡한 패턴을 학습할 수 있게 한다.</details>
```

---

## 출력 형태

| 형태 | 저장 위치 | 필요 설정 |
|------|-----------|-----------|
| Markdown | `output/제목.md` | 없음 |
| PDF | `output/제목.pdf` | 없음 (macOS: `brew install pango` 자동 처리) |
| Notion | Notion 페이지 | `config.env`에 API 키 |

---

## Notion 설정 (선택)

1. [Notion Integrations](https://www.notion.so/my-integrations)에서 새 integration 생성
2. 참고서를 저장할 Notion 페이지에 integration 연결
3. `config.env` 편집:

```bash
NOTION_API_KEY=secret_xxxxxxxxxxxx
NOTION_PAGE_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> 페이지 ID는 Notion 페이지 URL 마지막 32자리입니다.

---

## 요구 사항

- Python 3.10+
- [Claude Code](https://claude.ai/code)
- (선택) macOS PDF: `brew install pango`
- (선택) Notion 출력: Notion API 키

---

## 의존성 (자동 설치)

| 패키지 | 용도 | API 키 |
|--------|------|--------|
| `youtube-transcript-api` | 자막 추출 | 불필요 |
| `yt-dlp` | 오디오 다운로드 | 불필요 |
| `faster-whisper` | 로컬 음성→텍스트 | 불필요 |
| `notion-client` | Notion 출력 | 선택사항 |
| `weasyprint` | PDF 출력 | 불필요 |

---

## 참고

- **첫 실행 시:** faster-whisper 모델이 자동 다운로드됩니다 (약 수백MB, 1회).
- **처리 시간:** 영상 길이에 비례합니다. 10분 영상 기준 약 2-5분.
- **자막 없는 영상:** 음성 추출만으로 동작합니다.

---

## 라이선스

MIT
