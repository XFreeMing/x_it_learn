#!/usr/bin/env python3
"""清理极客时间文章目录

删除 HTML 文件，将 md 子目录中的文件提升一层，删除空的 md 目录。

用法:
    uv run scripts/cleanup_articles.py ./geekbang_articles           # 预览
    uv run scripts/cleanup_articles.py ./geekbang_articles --execute # 执行
"""
import argparse
import shutil
import sys
from pathlib import Path


def cleanup_directory(root_dir: Path, dry_run: bool = True) -> None:
    """清理文章目录
    
    Args:
        root_dir: 根目录
        dry_run: 预览模式（默认 True）
    """
    if not root_dir.is_dir():
        print(f"错误: {root_dir} 不是有效目录")
        return
    
    prefix = "[预览]" if dry_run else ""
    
    # 1. 删除 HTML 文件
    html_files = list(root_dir.rglob("*.html"))
    print(f"\n📄 删除 HTML 文件: {len(html_files)} 个")
    for html_file in html_files:
        print(f"  {prefix} 删除: {html_file.relative_to(root_dir)}")
        if not dry_run:
            html_file.unlink()
    
    # 2. 提升 md 目录中的文件
    md_dirs = [d for d in root_dir.rglob("md") if d.is_dir()]
    print(f"\n📁 处理 md 目录: {len(md_dirs)} 个")
    
    for md_dir in md_dirs:
        parent_dir = md_dir.parent
        md_files = list(md_dir.glob("*.md"))
        
        # 也处理 single 子目录
        single_dir = md_dir / "single"
        if single_dir.is_dir():
            md_files.extend(single_dir.glob("*.md"))
        
        print(f"  {md_dir.relative_to(root_dir)}: {len(md_files)} 个文件")
        
        for md_file in md_files:
            target = parent_dir / md_file.name
            print(f"    {prefix} 移动: {md_file.name} -> {parent_dir.name}/")
            if not dry_run:
                if target.exists():
                    target.unlink()  # 覆盖已存在的
                shutil.move(str(md_file), str(target))
        
        # 删除 md 目录
        if not dry_run:
            shutil.rmtree(md_dir, ignore_errors=True)
            print(f"    ✓ 已删除 md 目录")
    
    if dry_run:
        print(f"\n⚠️ 这是预览模式，未执行任何操作")
        print(f"   使用 --execute 参数实际执行")
    else:
        print(f"\n✅ 清理完成")


def main():
    parser = argparse.ArgumentParser(
        description="清理极客时间文章目录",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("directory", type=Path, help="要清理的目录")
    parser.add_argument("--execute", action="store_true", help="实际执行（默认只预览）")
    
    args = parser.parse_args()
    
    print(f"目标目录: {args.directory.absolute()}")
    cleanup_directory(args.directory, dry_run=not args.execute)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
