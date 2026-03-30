# YouTube Study Reference Generator

YouTube 영상 링크 하나로 **학습 참고서**를 자동 생성합니다.

자막과 음성을 모두 추출·병합한 뒤, 맥락 분석 → 웹서치 고도화 → 교육적 구조화를 거쳐 **읽기 쉽고 바로 따라할 수 있는 학습 자료**로 변환합니다.

친구에게 설명하듯 자연스러운 문체로, 비유·시각화·실전 가이드를 포함한 완결성 있는 참고서를 만들어줘요.

**출력 형태: Notion / Markdown / PDF(디자인 적용) 중 선택**

---

## 빠른 설치

```bash
git clone https://github.com/gmkdh34-afk/youtube-for-study.git
cd youtube-for-study
bash install.sh
```

설치 스크립트가 Python 버전, 시스템 의존성(macOS pango), 패키지를 자동으로 처리합니다.

---

## 사용법

Claude Code를 이 프로젝트 디렉토리에서 열고:

```
/study https://www.youtube.com/watch?v=YOUR_VIDEO_ID
```

Claude Code가 알아서 진행합니다:

1. YouTube 자막 추출
2. 오디오 다운로드 → 음성 텍스트 변환 (faster-whisper, 로컬)
3. 자막 + 음성 텍스트 병합
4. **맥락 분석** — 주제, 개념, 흐름, 부족한 부분 파악
5. **웹서치 고도화** — 공식 문서, 최신 정보, 보완 자료 조사
6. **교육적 구조화** — 학습 목표, 비유, 시각화, 실전 가이드 포함한 참고서 작성
7. 출력 형태 선택 → 저장

---

## 출력 예시

```markdown
# Paperclip으로 AI 에이전트 회사 만들기
> 출처: https://youtube.com/...

## 이 문서에서 배우는 것
> - Paperclip이 뭔지, 왜 갑자기 이렇게 핫해졌는지 이해할 수 있어요
> - 터미널 명령어 하나로 설치하고 첫 AI 회사를 만들 수 있어요
> ...

## 1. 왜 Paperclip이 필요한 건데?

> 🎯 **이 장을 마치면:** Paperclip이 해결하는 문제가 뭔지 설명할 수 있어요.

### 1.1 AI 에이전트 20개를 돌리면 생기는 일

이거 겪어보신 분들은 바로 공감하실 텐데요...

> ✅ **지금 바로 해보기:** 터미널에서 `node --version` 확인해보세요!

## 지금 바로 시작하기 — 30분 실전 가이드
> 1. SSD나 문서 폴더를 열어보세요
> 2. ...
> 완벽하지 않아도 괜찮아요!

## 핵심 정리 & 복습
### 복습 퀴즈
**Q1.** 질문 내용
<details><summary>정답 보기</summary>정답 + 해설</details>
```

---

## PDF 디자인

PDF 출력 시 프리미엄 교육 교재 스타일이 자동 적용됩니다:

- 네이비 그라데이션 **표지**
- 대/중목차가 시각적으로 구분되는 **스타일 목차**
- 이모지 기반 **콜아웃 박스** (학습목표, 비유, 핵심정리, 주의)
- 네이비 헤더 + 교차행 배경의 **스타일 테이블**
- JetBrains Mono 폰트의 **코드 블록**
- 자동 **페이지 번호** 및 상단 문서 제목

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
| `markdown` | Markdown→HTML 변환 | 불필요 |
| `weasyprint` | PDF 렌더링 | 불필요 |
| `notion-client` | Notion 출력 | 선택사항 |

---

## 참고

- **첫 실행 시:** faster-whisper 모델이 자동 다운로드됩니다 (약 수백MB, 1회).
- **처리 시간:** 영상 길이에 비례합니다. 10분 영상 기준 약 2~5분.
- **자막 없는 영상:** 음성 추출만으로 동작합니다.

---

## 라이선스

MIT
