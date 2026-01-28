#!/usr/bin/env python3
"""HTML 转 Markdown 工具

支持单文件和按章节分割两种模式。

用法:
    uv run scripts/html_to_md.py input.html                    # 单文件模式
    uv run scripts/html_to_md.py input.html --chapters         # 章节分割模式
    uv run scripts/html_to_md.py input.html -o output_dir      # 指定输出目录
"""
import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.html_utils import (
    read_html,
    get_section_nodes,
    get_section_title,
    copy_assets,
    rewrite_media_urls,
    slugify,
)

try:
    from markdownify import markdownify as to_markdown
except ImportError:
    print("请安装 markdownify: uv sync --extra markdown")
    sys.exit(1)


@dataclass
class MarkdownDocument:
    """Markdown 文档"""
    index: int
    title: str
    content: str
    file_name: str
    output_path: Path


def fragment_to_markdown(fragment_html: str) -> str:
    """HTML 片段转 Markdown"""
    markdown = to_markdown(
        fragment_html,
        heading_style="ATX",
        bullets="-",
        escape_underscores=False,
        escape_asterisks=False,
    )
    return markdown.strip()


def write_markdown(output_path: Path, content: str) -> None:
    """写入 Markdown 文件"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content + "\n", encoding="utf-8")


def convert_chapters(html_path: Path, output_root: Path) -> List[MarkdownDocument]:
    """按章节分割转换
    
    Args:
        html_path: HTML 文件路径
        output_root: 输出根目录
    
    Returns:
        生成的 Markdown 文档列表
    """
    from bs4 import BeautifulSoup
    
    html_path = html_path.resolve()
    soup = read_html(html_path)
    body = soup.body or soup
    sections = get_section_nodes(body)
    
    chapters_dir = output_root / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    destination_assets = copy_assets(html_path, output_root)
    
    documents: List[MarkdownDocument] = []
    for index, section in enumerate(sections, start=1):
        title = get_section_title(section, index)
        slug = slugify(title) or f"section-{index:04d}"
        file_name = f"{index:04d}-{slug}.md"
        output_path = chapters_dir / file_name
        
        fragment = BeautifulSoup(str(section), "html.parser")
        rewrite_media_urls(fragment, html_path, destination_assets, output_path.parent)
        markdown = fragment_to_markdown(str(fragment))
        write_markdown(output_path, markdown)
        
        documents.append(MarkdownDocument(
            index=index,
            title=title,
            content=markdown,
            file_name=file_name,
            output_path=output_path,
        ))
        print(f"  [{index}] {title} -> {file_name}")
    
    return documents


def convert_single(html_path: Path, output_root: Path) -> MarkdownDocument:
    """单文件转换
    
    Args:
        html_path: HTML 文件路径
        output_root: 输出根目录
    
    Returns:
        生成的 Markdown 文档
    """
    from bs4 import BeautifulSoup
    
    html_path = html_path.resolve()
    soup = read_html(html_path)
    body = soup.body or soup
    
    single_dir = output_root / "single"
    single_dir.mkdir(parents=True, exist_ok=True)
    destination_assets = copy_assets(html_path, output_root)
    
    output_path = single_dir / f"{html_path.stem}.md"
    working = BeautifulSoup(str(body), "html.parser")
    rewrite_media_urls(working, html_path, destination_assets, output_path.parent)
    markdown = fragment_to_markdown(str(working))
    write_markdown(output_path, markdown)
    
    title = soup.title.string if soup.title else html_path.stem
    print(f"  {title} -> {output_path.name}")
    
    return MarkdownDocument(
        index=1,
        title=title or html_path.stem,
        content=markdown,
        file_name=output_path.name,
        output_path=output_path,
    )


def main():
    parser = argparse.ArgumentParser(
        description="HTML 转 Markdown 工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("input", type=Path, help="输入 HTML 文件")
    parser.add_argument("-o", "--output", type=Path, help="输出目录（默认: <input>_md）")
    parser.add_argument("--chapters", action="store_true", help="按章节分割输出")
    
    args = parser.parse_args()
    
    if not args.input.is_file():
        print(f"错误: 文件不存在 {args.input}")
        return 1
    
    output_root = args.output or args.input.parent / f"{args.input.stem}_md"
    
    print(f"转换: {args.input}")
    print(f"输出: {output_root}")
    
    if args.chapters:
        docs = convert_chapters(args.input, output_root)
        print(f"\n完成: 共 {len(docs)} 个章节")
    else:
        doc = convert_single(args.input, output_root)
        print(f"\n完成: {doc.output_path}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
