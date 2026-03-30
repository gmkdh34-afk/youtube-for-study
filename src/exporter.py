# src/exporter.py
import argparse
import os
import markdown
from notion_client import Client

try:
    from weasyprint import HTML
    _HAS_WEASYPRINT = True
except OSError:
    HTML = None  # type: ignore[assignment,misc]
    _HAS_WEASYPRINT = False


def safe_filename(title: str) -> str:
    """파일 이름으로 사용할 수 있도록 특수문자를 제거하고 길이를 제한한다."""
    for char in r'/\:*?"<>|':
        title = title.replace(char, "_")
    title = title.replace(" ", "_")
    return title[:60]


def export_markdown(content: str, title: str, output_dir: str = "output") -> str:
    """Markdown 파일로 저장한다. 저장된 파일 경로를 반환한다."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, f"{safe_filename(title)}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def export_pdf(content: str, title: str, output_dir: str = "output") -> str:
    """Markdown → HTML → PDF로 변환하여 저장한다. 저장된 파일 경로를 반환한다."""
    if not _HAS_WEASYPRINT:
        raise ImportError(
            "weasyprint를 사용할 수 없습니다. macOS에서는 다음을 실행하세요:\n"
            "  brew install pango\n"
            "이후 재설치: pip install --force-reinstall weasyprint"
        )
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

    # Notion API는 한 번에 최대 100개 블록만 허용합니다
    first_chunk = blocks[:100]
    response = notion.pages.create(
        parent={"page_id": page_id},
        properties={"title": {"title": [{"text": {"content": title}}]}},
        children=first_chunk,
    )
    page_id_new = response["id"]

    # 나머지 블록을 100개씩 추가합니다
    for i in range(100, len(blocks), 100):
        chunk = blocks[i:i + 100]
        notion.blocks.children.append(block_id=page_id_new, children=chunk)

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
    else:
        raise ValueError(f"지원하지 않는 형식: {args.format}")

    print(f"내보내기 완료: {result}")
