"""HTML 解析和转换工具函数"""
import os
import re
import shutil
from pathlib import Path, PurePosixPath
from typing import List, Optional, Sequence
from urllib.parse import urlparse

from bs4 import BeautifulSoup, Tag


def sanitize_text(value: str) -> str:
    """清理文本：去除多余空白"""
    cleaned = re.sub(r"\s+", " ", value or "").strip()
    return cleaned


def slugify(value: str) -> str:
    """生成 URL 友好的 slug"""
    text = sanitize_text(value)
    slug = re.sub(r"[^0-9A-Za-z]+", "-", text).strip("-")
    return slug.lower()


def safe_filename(name: str, max_length: int = 200) -> str:
    """生成安全的文件名
    
    Args:
        name: 原始文件名
        max_length: 最大长度
    
    Returns:
        安全的文件名
    """
    # 移除非法字符
    safe = "".join([c for c in name if c.isalnum() or c in (" ", "-", "_", ".")]).strip()
    return safe[:max_length] if safe else "untitled"


def read_html(path: Path) -> BeautifulSoup:
    """读取 HTML 文件并解析
    
    Args:
        path: HTML 文件路径
    
    Returns:
        BeautifulSoup 对象
    """
    html_text = path.read_text(encoding="utf-8")
    return BeautifulSoup(html_text, "html.parser")


def get_section_nodes(body: Tag | BeautifulSoup) -> Sequence[Tag]:
    """获取文档中的 section 节点
    
    Args:
        body: HTML body 元素
    
    Returns:
        section 标签列表
    """
    sections: List[Tag] = []
    for child in body.children:
        if isinstance(child, Tag) and child.name == "section":
            sections.append(child)
    if sections:
        return sections
    if isinstance(body, Tag):
        return [body]
    if body.body:
        return [body.body]
    return [body]


def get_section_title(section: Tag, index: int) -> str:
    """获取 section 的标题
    
    Args:
        section: section 标签
        index: section 索引（作为备用标题）
    
    Returns:
        标题字符串
    """
    for level in ["h1", "h2", "h3", "h4", "h5", "h6"]:
        heading = section.find(level)
        if heading and heading.get_text(strip=True):
            return heading.get_text(strip=True)
    dataset_title = section.get("data-title") or section.get("data-source")
    if dataset_title:
        return sanitize_text(str(dataset_title))
    return f"Section {index}"


def copy_assets(html_path: Path, output_root: Path) -> Optional[Path]:
    """复制 HTML 关联的资源文件
    
    Args:
        html_path: HTML 文件路径
        output_root: 输出根目录
    
    Returns:
        目标资源目录路径，如果没有资源则返回 None
    """
    source_assets = html_path.parent / f"{html_path.stem}_assets"
    if not source_assets.is_dir():
        return None
    destination = output_root / "assets"
    shutil.copytree(source_assets, destination, dirs_exist_ok=True)
    return destination


def relativize_asset(
    url_value: str,
    html_dir: Path,
    source_assets: Path,
    destination_assets: Path,
    output_parent: Path,
) -> str:
    """将资源 URL 转换为相对路径
    
    Args:
        url_value: 原始 URL
        html_dir: HTML 文件所在目录
        source_assets: 源资源目录
        destination_assets: 目标资源目录
        output_parent: 输出文件父目录
    
    Returns:
        相对路径 URL
    """
    parsed = urlparse(url_value)
    if parsed.scheme and parsed.scheme not in ("", "data"):
        return url_value
    if parsed.scheme == "data" or parsed.netloc:
        return url_value
    
    path_part = parsed.path
    if not path_part:
        return url_value
    
    candidate = (html_dir / Path(path_part)).resolve()
    try:
        rel_inside = candidate.relative_to(source_assets.resolve())
    except ValueError:
        return url_value
    
    target = (destination_assets / rel_inside).resolve()
    relative_path = os.path.relpath(target, output_parent)
    posix_relative = PurePosixPath(relative_path).as_posix()
    
    rebuilt = posix_relative
    if parsed.query:
        rebuilt = f"{rebuilt}?{parsed.query}"
    if parsed.fragment:
        rebuilt = f"{rebuilt}#{parsed.fragment}"
    return rebuilt


def rewrite_media_urls(
    soup: BeautifulSoup,
    html_path: Path,
    destination_assets: Optional[Path],
    output_parent: Path,
) -> None:
    """重写 HTML 中的媒体资源 URL
    
    Args:
        soup: BeautifulSoup 对象
        html_path: 原始 HTML 文件路径
        destination_assets: 目标资源目录
        output_parent: 输出文件父目录
    """
    html_dir = html_path.parent
    source_assets = html_dir / f"{html_path.stem}_assets"
    if not source_assets.is_dir() or destination_assets is None:
        return
    
    # 处理 img 标签
    for img in soup.find_all("img"):
        src = img.get("src")
        if src:
            img["src"] = relativize_asset(
                src, html_dir, source_assets, destination_assets, output_parent
            )
        srcset = img.get("srcset")
        if srcset:
            rewritten: List[str] = []
            for candidate in srcset.split(","):
                chunk = candidate.strip()
                if not chunk:
                    continue
                if " " in chunk:
                    path_part, descriptor = chunk.split(" ", 1)
                else:
                    path_part, descriptor = chunk, ""
                new_path = relativize_asset(
                    path_part, html_dir, source_assets, destination_assets, output_parent
                )
                rewritten.append(f"{new_path} {descriptor}".strip())
            if rewritten:
                img["srcset"] = ", ".join(rewritten)
    
    # 处理 a 标签
    for anchor in soup.find_all("a"):
        href = anchor.get("href")
        if not href or href.startswith("#"):
            continue
        parsed = urlparse(href)
        if parsed.scheme and parsed.scheme not in ("", "data"):
            continue
        if parsed.netloc:
            continue
        new_href = relativize_asset(
            href, html_dir, source_assets, destination_assets, output_parent
        )
        anchor["href"] = new_href
