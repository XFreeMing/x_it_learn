"""文件操作工具函数"""
from pathlib import Path
from typing import Iterator


def ensure_dir(path: str | Path) -> Path:
    """确保目录存在，不存在则创建"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def list_files(
    directory: str | Path,
    pattern: str = "*",
    recursive: bool = False
) -> Iterator[Path]:
    """列出目录中的文件
    
    Args:
        directory: 目标目录
        pattern: 匹配模式，如 "*.pdf"
        recursive: 是否递归子目录
    
    Yields:
        匹配的文件路径
    """
    p = Path(directory)
    if recursive:
        yield from p.rglob(pattern)
    else:
        yield from p.glob(pattern)


def get_safe_filename(name: str, max_length: int = 200) -> str:
    """生成安全的文件名，移除非法字符"""
    illegal_chars = '<>:"/\\|?*'
    for char in illegal_chars:
        name = name.replace(char, '_')
    return name[:max_length].strip()
