"""
Markdown → 스타일링된 HTML → PDF 변환기
프리미엄 교육 교재 스타일의 PDF를 생성한다.
"""

import argparse
import os
import re
import markdown
from markdown.extensions.toc import TocExtension


def safe_filename(title: str) -> str:
    for char in r'/\:*?"<>|':
        title = title.replace(char, "_")
    title = title.replace(" ", "_")
    return title[:60]


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;900&family=Noto+Serif+KR:wght@400;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {{
    --navy: #0f172a;
    --navy-light: #1e293b;
    --slate: #334155;
    --slate-mid: #64748b;
    --slate-light: #94a3b8;
    --warm: #dc6843;
    --warm-light: #fef0ec;
    --warm-dark: #c2512e;
    --teal: #0d9488;
    --teal-light: #ecfdf5;
    --blue: #3b82f6;
    --blue-light: #eff6ff;
    --amber: #d97706;
    --amber-light: #fffbeb;
    --bg: #ffffff;
    --bg-alt: #f8fafc;
    --border: #e2e8f0;
    --text: #1e293b;
    --text-secondary: #475569;
}}

@page {{
    size: A4;
    margin: 2.2cm 2cm 2.5cm 2cm;

    @bottom-center {{
        content: counter(page);
        font-family: 'Noto Sans KR', sans-serif;
        font-size: 9pt;
        color: var(--slate-mid);
    }}

    @top-right {{
        content: "{title}";
        font-family: 'Noto Sans KR', sans-serif;
        font-size: 7.5pt;
        color: var(--slate-light);
        letter-spacing: 0.5px;
    }}
}}

@page :first {{
    margin-top: 0;
    @top-right {{ content: none; }}
    @bottom-center {{ content: none; }}
}}

* {{
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}}

body {{
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 10pt;
    line-height: 1.75;
    color: var(--text);
    background: var(--bg);
}}

/* ── 표지 ── */
.cover {{
    page-break-after: always;
    height: 100vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 3cm 1cm;
    background: linear-gradient(160deg, #0f172a 0%, #1e3a5f 40%, #0f172a 100%);
    margin: -2.2cm -2cm -2.5cm -2cm;
    padding: 6cm 3cm;
}}

.cover-accent {{
    width: 60px;
    height: 4px;
    background: var(--warm);
    margin-bottom: 2cm;
    border-radius: 2px;
}}

.cover-title {{
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 28pt;
    font-weight: 900;
    color: #ffffff;
    line-height: 1.3;
    margin-bottom: 1cm;
    letter-spacing: -0.5px;
}}

.cover-subtitle {{
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 11pt;
    font-weight: 300;
    color: #94a3b8;
    line-height: 1.8;
    margin-bottom: 2cm;
}}

.cover-meta {{
    font-size: 8.5pt;
    color: #64748b;
    border-top: 1px solid #334155;
    padding-top: 0.8cm;
}}

.cover-meta a {{
    color: var(--warm);
    text-decoration: none;
}}

/* ── 제목 계층 ── */
h1 {{
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 22pt;
    font-weight: 900;
    color: var(--navy);
    margin: 0 0 0.8cm 0;
    padding-bottom: 0.4cm;
    border-bottom: 3px solid var(--warm);
    letter-spacing: -0.5px;
    line-height: 1.3;
    page-break-after: avoid;
}}

h2 {{
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 16pt;
    font-weight: 700;
    color: var(--navy);
    margin: 1.5cm 0 0.5cm 0;
    padding: 0.3cm 0 0.3cm 0.5cm;
    border-left: 4px solid var(--warm);
    page-break-after: avoid;
    letter-spacing: -0.3px;
}}

h3 {{
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 12.5pt;
    font-weight: 600;
    color: var(--navy-light);
    margin: 1cm 0 0.4cm 0;
    page-break-after: avoid;
}}

h4 {{
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 10.5pt;
    font-weight: 600;
    color: var(--slate);
    margin: 0.7cm 0 0.3cm 0;
    page-break-after: avoid;
}}

/* ── 본문 ── */
p {{
    margin: 0 0 0.4cm 0;
    text-align: justify;
    word-break: keep-all;
}}

strong {{
    font-weight: 700;
    color: var(--navy);
}}

em {{
    font-style: italic;
    color: var(--slate);
}}

a {{
    color: var(--blue);
    text-decoration: none;
    border-bottom: 1px solid #bfdbfe;
}}

/* ── 인용/콜아웃 ── */
blockquote {{
    margin: 0.5cm 0;
    padding: 0.5cm 0.7cm;
    border-radius: 6px;
    font-size: 9.5pt;
    line-height: 1.7;
    page-break-inside: avoid;
}}

/* 기본 blockquote */
blockquote {{
    background: var(--bg-alt);
    border-left: 4px solid var(--border);
    color: var(--text-secondary);
}}

/* 학습 목표 🎯 */
blockquote.callout-target {{
    background: var(--blue-light);
    border-left: 4px solid var(--blue);
    color: var(--navy);
}}

/* 쉽게 이해하기 💡 */
blockquote.callout-bulb {{
    background: var(--amber-light);
    border-left: 4px solid var(--amber);
    color: var(--navy);
}}

/* 핵심 정리 📌 */
blockquote.callout-pin {{
    background: var(--teal-light);
    border-left: 4px solid var(--teal);
    color: var(--navy);
}}

/* 주의/경고 ⚠️ */
blockquote.callout-warn {{
    background: var(--warm-light);
    border-left: 4px solid var(--warm);
    color: var(--navy);
}}

/* ── 리스트 ── */
ul, ol {{
    margin: 0.3cm 0 0.5cm 0.8cm;
    padding: 0;
}}

li {{
    margin: 0.15cm 0;
    padding-left: 0.2cm;
}}

li > ul, li > ol {{
    margin: 0.1cm 0 0.1cm 0.6cm;
}}

/* 체크박스 스타일 */
li input[type="checkbox"] {{
    margin-right: 0.3cm;
    accent-color: var(--teal);
    transform: scale(1.1);
}}

/* ── 코드 ── */
code {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 8.5pt;
    background: #f1f5f9;
    padding: 1px 5px;
    border-radius: 3px;
    color: var(--warm-dark);
    border: 1px solid var(--border);
}}

pre {{
    margin: 0.5cm 0;
    padding: 0.6cm;
    background: var(--navy);
    border-radius: 8px;
    overflow-x: auto;
    page-break-inside: avoid;
}}

pre code {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 8.5pt;
    line-height: 1.6;
    color: #e2e8f0;
    background: none;
    border: none;
    padding: 0;
}}

/* ── 표 ── */
table {{
    width: 100%;
    border-collapse: collapse;
    margin: 0.5cm 0;
    font-size: 9pt;
    page-break-inside: avoid;
}}

thead {{
    background: var(--navy);
}}

thead th {{
    padding: 0.35cm 0.4cm;
    text-align: left;
    font-weight: 600;
    color: #ffffff;
    font-size: 8.5pt;
    letter-spacing: 0.3px;
    border: none;
}}

tbody td {{
    padding: 0.3cm 0.4cm;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
    line-height: 1.6;
}}

tbody tr:nth-child(even) {{
    background: var(--bg-alt);
}}

tbody tr:hover {{
    background: #f1f5f9;
}}

/* ── 구분선 ── */
hr {{
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border), transparent);
    margin: 1cm 0;
}}

/* ── details (퀴즈) ── */
details {{
    margin: 0.4cm 0;
    padding: 0.4cm 0.6cm;
    background: var(--bg-alt);
    border: 1px solid var(--border);
    border-radius: 6px;
    page-break-inside: avoid;
}}

details summary {{
    font-weight: 600;
    color: var(--blue);
    cursor: pointer;
    font-size: 9.5pt;
}}

details > p, details > div {{
    margin-top: 0.3cm;
    padding-top: 0.3cm;
    border-top: 1px dashed var(--border);
    font-size: 9.5pt;
}}

/* ── Mermaid placeholder ── */
.mermaid-placeholder {{
    margin: 0.5cm 0;
    padding: 0.8cm;
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    border: 2px dashed var(--border);
    border-radius: 8px;
    text-align: center;
    color: var(--slate-mid);
    font-size: 9pt;
    font-style: italic;
    page-break-inside: avoid;
}}

/* ── 페이지 나누기 ── */
h2 {{
    page-break-before: auto;
}}

.page-break {{
    page-break-before: always;
}}

/* ── 목차 스타일 ── */
.toc-section {{
    page-break-after: always;
    padding: 0.5cm 0;
}}

.toc-section h2 {{
    border-left: none;
    padding-left: 0;
    text-align: center;
    border-bottom: 3px solid var(--navy);
    padding-bottom: 0.4cm;
    margin-bottom: 1cm;
    font-size: 18pt;
}}

.toc-list {{
    list-style: none;
    margin: 0;
    padding: 0;
}}

.toc-major {{
    margin: 0.15cm 0 0 0;
    padding: 0.4cm 0.5cm;
    background: var(--navy);
    color: #ffffff;
    font-weight: 700;
    font-size: 10.5pt;
    border-radius: 4px;
    letter-spacing: 0.2px;
}}

.toc-major a {{
    color: #ffffff;
    text-decoration: none;
    border-bottom: none;
}}

.toc-sub-list {{
    list-style: none;
    margin: 0;
    padding: 0;
}}

.toc-minor {{
    padding: 0.25cm 0.5cm 0.25cm 1.2cm;
    border-bottom: 1px solid var(--border);
    font-weight: 400;
    font-size: 9.5pt;
    color: var(--text-secondary);
    position: relative;
}}

.toc-minor::before {{
    content: "›";
    position: absolute;
    left: 0.7cm;
    color: var(--warm);
    font-weight: 700;
    font-size: 11pt;
}}

.toc-minor a {{
    color: var(--text-secondary);
    text-decoration: none;
    border-bottom: none;
}}

.toc-minor:last-child {{
    border-bottom: none;
    margin-bottom: 0.3cm;
}}

</style>
</head>
<body>
{cover}
{content}
</body>
</html>"""


def build_toc_html(md_content: str) -> str:
    """마크다운 목차 섹션을 파싱하여 스타일된 HTML 목차를 생성한다."""
    lines = md_content.split("\n")
    in_toc = False
    toc_lines = []

    for line in lines:
        if line.strip() == "## 목차":
            in_toc = True
            continue
        if in_toc:
            if line.startswith("---") or (line.startswith("## ") and "목차" not in line):
                break
            if line.strip():
                toc_lines.append(line)

    if not toc_lines:
        return ""

    html_parts = ['<div class="toc-section">', '<h2>목차</h2>', '<ul class="toc-list">']
    i = 0
    while i < len(toc_lines):
        line = toc_lines[i].strip()
        # 대목차: "1. [제목](링크)" 패턴
        major_match = re.match(r'^(\d+)\.\s+\[(.+?)\]\((.+?)\)$', line)
        if major_match:
            num, title, link = major_match.groups()
            html_parts.append(f'<li class="toc-major"><a href="{link}">{num}. {title}</a></li>')
            # 이어지는 중목차 수집
            sub_items = []
            j = i + 1
            while j < len(toc_lines):
                sub_line = toc_lines[j].strip()
                sub_match = re.match(r'^(\d+\.\d+)\s+\[(.+?)\]\((.+?)\)$', sub_line)
                if sub_match:
                    sub_num, sub_title, sub_link = sub_match.groups()
                    sub_items.append((sub_num, sub_title, sub_link))
                    j += 1
                else:
                    break
            if sub_items:
                html_parts.append('<ul class="toc-sub-list">')
                for sub_num, sub_title, sub_link in sub_items:
                    html_parts.append(f'<li class="toc-minor"><a href="{sub_link}">{sub_num} {sub_title}</a></li>')
                html_parts.append('</ul>')
            i = j
        else:
            i += 1

    html_parts.append('</ul>')
    html_parts.append('</div>')
    return "\n".join(html_parts)


def classify_blockquotes(html: str) -> str:
    """blockquote에 이모지 기반 CSS 클래스를 부여한다."""
    replacements = [
        ("🎯", "callout-target"),
        ("💡", "callout-bulb"),
        ("📌", "callout-pin"),
        ("⚠️", "callout-warn"),
        ("⚠", "callout-warn"),
    ]
    for emoji, cls in replacements:
        html = html.replace(
            f"<blockquote>\n<p>{emoji}",
            f'<blockquote class="{cls}">\n<p>{emoji}',
        )
        html = html.replace(
            f"<blockquote>\n<p> {emoji}",
            f'<blockquote class="{cls}">\n<p>{emoji}',
        )
    return html


def convert_mermaid_blocks(html: str) -> str:
    """mermaid 코드블록을 플레이스홀더로 변환한다 (WeasyPrint은 mermaid를 렌더링하지 못한다)."""
    pattern = r'<pre><code class="language-mermaid">(.*?)</code></pre>'

    def replacer(m):
        code = m.group(1)
        # 다이어그램 타입 추출
        first_line = code.strip().split("\n")[0]
        diagram_type = "다이어그램"
        if "graph" in first_line or "flowchart" in first_line:
            diagram_type = "흐름도"
        elif "sequenceDiagram" in first_line:
            diagram_type = "시퀀스 다이어그램"
        elif "classDiagram" in first_line:
            diagram_type = "클래스 다이어그램"
        elif "gantt" in first_line:
            diagram_type = "간트 차트"

        # 노드/참여자 이름 추출하여 구조 설명
        nodes = re.findall(r'\[([^\]]+)\]', code)
        participants = re.findall(r'participant\s+\w+\s+as\s+(.+)', code)
        elements = nodes or participants

        desc = f"📊 {diagram_type}"
        if elements:
            sample = elements[:5]
            desc += f" — 주요 요소: {', '.join(sample)}"
            if len(elements) > 5:
                desc += f" 외 {len(elements) - 5}개"

        return f'<div class="mermaid-placeholder">{desc}<br/><small>(Mermaid 다이어그램 — Markdown 버전에서 렌더링 가능)</small></div>'

    return re.sub(pattern, replacer, html, flags=re.DOTALL)


def extract_title_and_subtitle(md_content: str) -> tuple:
    """마크다운에서 제목과 부제(출처 등)를 추출한다."""
    lines = md_content.strip().split("\n")
    title = ""
    subtitle = ""
    for line in lines:
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("> 출처:") and not subtitle:
            subtitle = line[2:].strip()
    return title, subtitle


def build_cover(title: str, subtitle: str, url: str) -> str:
    """표지 HTML을 생성한다."""
    return f"""
    <div class="cover">
        <div class="cover-accent"></div>
        <div class="cover-title">{title}</div>
        <div class="cover-subtitle">이 문서는 YouTube 영상의 내용을 20년 경력의 교육 전문가 관점으로<br/>
        재구성한 학습 참고서입니다.</div>
        <div class="cover-meta">
            출처: <a href="{url}">{url}</a><br/>
            생성일: 2026년 3월 · AI 기반 자동 구조화
        </div>
    </div>
    """


def markdown_to_styled_pdf(md_content: str, title: str, url: str, output_dir: str = "output") -> str:
    """마크다운을 스타일링된 PDF로 변환한다."""
    try:
        from weasyprint import HTML
    except (ImportError, OSError) as e:
        raise ImportError(f"weasyprint를 사용할 수 없습니다: {e}")

    os.makedirs(output_dir, exist_ok=True)

    # 마크다운 → HTML 변환
    html_body = markdown.markdown(
        md_content,
        extensions=["tables", "fenced_code", "codehilite", "toc", "md_in_html"],
    )

    # 커스텀 목차 생성 및 교체
    toc_html = build_toc_html(md_content)
    if toc_html:
        # 마크다운이 생성한 기본 목차 섹션을 제거하고 커스텀 목차로 교체
        toc_pattern = r'<h2[^>]*>목차</h2>\s*<ol>.*?</ol>'
        html_body = re.sub(toc_pattern, toc_html, html_body, count=1, flags=re.DOTALL)
        # ol이 아닌 경우 (번호 없는 리스트)
        if "목차" in html_body and toc_html not in html_body:
            toc_pattern2 = r'<h2[^>]*>목차</h2>.*?(?=<hr|<h2)'
            html_body = re.sub(toc_pattern2, toc_html, html_body, count=1, flags=re.DOTALL)

    # 콜아웃 분류
    html_body = classify_blockquotes(html_body)

    # Mermaid 블록 변환
    html_body = convert_mermaid_blocks(html_body)

    # 체크박스 변환
    html_body = html_body.replace("[ ]", '<input type="checkbox" disabled/>')
    html_body = html_body.replace("[x]", '<input type="checkbox" checked disabled/>')

    # 제목과 부제 추출
    doc_title, doc_subtitle = extract_title_and_subtitle(md_content)
    if not doc_title:
        doc_title = title

    # 표지 생성
    cover = build_cover(doc_title, doc_subtitle, url)

    # 최종 HTML 조합
    full_html = HTML_TEMPLATE.format(
        title=doc_title,
        cover=cover,
        content=html_body,
    )

    # PDF 생성
    path = os.path.join(output_dir, f"{safe_filename(title)}.pdf")
    HTML(string=full_html).write_pdf(path)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="디자인된 PDF 생성")
    parser.add_argument("--input", required=True, help="마크다운 파일 경로")
    parser.add_argument("--title", required=True, help="문서 제목")
    parser.add_argument("--url", default="", help="YouTube URL")
    parser.add_argument("--output-dir", default="output", help="출력 디렉토리")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        content = f.read()

    result = markdown_to_styled_pdf(content, args.title, args.url, args.output_dir)
    print(f"PDF 생성 완료: {result}")
