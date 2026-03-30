#!/usr/bin/env bash
set -e

# YouTube Study Reference Generator — 원클릭 설치 스크립트

BOLD="\033[1m"
GREEN="\033[32m"
YELLOW="\033[33m"
RED="\033[31m"
RESET="\033[0m"

info()    { echo -e "${BOLD}[INFO]${RESET}  $1"; }
success() { echo -e "${GREEN}[OK]${RESET}    $1"; }
warn()    { echo -e "${YELLOW}[WARN]${RESET}  $1"; }
error()   { echo -e "${RED}[ERROR]${RESET} $1"; exit 1; }

echo ""
echo -e "${BOLD}YouTube Study Reference Generator — 설치${RESET}"
echo "────────────────────────────────────────"
echo ""

# 1. Python 버전 확인 (3.10 이상 필요)
info "Python 버전 확인 중..."
if ! command -v python3 &>/dev/null; then
    error "Python 3가 설치되어 있지 않습니다. https://www.python.org/downloads/ 에서 설치하세요."
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
REQUIRED="3.10"

if python3 -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    success "Python ${PYTHON_VERSION} 확인됨"
else
    error "Python ${REQUIRED} 이상이 필요합니다. 현재 버전: ${PYTHON_VERSION}"
fi

# 2. pip 확인
info "pip 확인 중..."
if ! python3 -m pip --version &>/dev/null; then
    error "pip를 찾을 수 없습니다. Python 설치를 확인하세요."
fi
success "pip 확인됨"

# 3. macOS PDF 지원: pango 설치 확인
if [[ "$(uname)" == "Darwin" ]]; then
    info "macOS 감지 — PDF 지원을 위한 pango 확인 중..."
    if ! command -v brew &>/dev/null; then
        warn "Homebrew가 없어 pango를 자동 설치할 수 없습니다."
        warn "PDF 출력을 사용하려면 나중에 'brew install pango'를 실행하세요."
    elif ! brew list pango &>/dev/null 2>&1; then
        info "pango 설치 중 (PDF 출력용)..."
        brew install pango
        success "pango 설치 완료"
    else
        success "pango 이미 설치됨"
    fi
fi

# 4. Python 의존성 설치
info "Python 패키지 설치 중..."
python3 -m pip install -r requirements.txt --quiet
success "패키지 설치 완료"

# macOS에서 weasyprint 재설치 (pango 연동)
if [[ "$(uname)" == "Darwin" ]] && command -v brew &>/dev/null && brew list pango &>/dev/null 2>&1; then
    info "weasyprint pango 연동 중..."
    python3 -m pip install --force-reinstall weasyprint --quiet
    success "weasyprint 재설치 완료"
fi

# 5. config.env 설정
if [ ! -f "config.env" ]; then
    info "config.env 생성 중..."
    cp config.example.env config.env
    success "config.env 생성됨 (Notion 사용 시 편집 필요)"
else
    success "config.env 이미 존재함"
fi

# 6. 완료
echo ""
echo "────────────────────────────────────────"
echo -e "${GREEN}${BOLD}설치 완료!${RESET}"
echo ""
echo "사용법:"
echo "  1. Claude Code를 이 디렉토리에서 실행하세요"
echo "  2. /study <YouTube URL> 을 입력하세요"
echo ""
echo "  예) /study https://www.youtube.com/watch?v=dQw4w9WgXcQ"
echo ""
echo "Notion 출력을 사용하려면:"
echo "  config.env 파일에 NOTION_API_KEY와 NOTION_PAGE_ID를 입력하세요."
echo "  (https://www.notion.so/my-integrations 에서 API 키 발급)"
echo ""
