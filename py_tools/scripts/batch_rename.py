#!/usr/bin/env python3
"""批量重命名文件工具

示例用法:
    # 添加前缀
    uv run scripts/batch_rename.py ./docs --prefix "2024_"
    
    # 添加后缀（在扩展名前）
    uv run scripts/batch_rename.py ./docs --suffix "_backup"
    
    # 替换文本
    uv run scripts/batch_rename.py ./docs --replace "old:new"
    
    # 预览模式（不实际执行）
    uv run scripts/batch_rename.py ./docs --prefix "test_" --dry-run
"""
import argparse
import sys
from pathlib import Path

# 添加项目根目录到路径，支持独立运行
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.file_utils import list_files, get_safe_filename


def rename_file(
    file_path: Path,
    prefix: str = "",
    suffix: str = "",
    replace: tuple[str, str] | None = None,
    dry_run: bool = False
) -> Path | None:
    """重命名单个文件"""
    stem = file_path.stem
    ext = file_path.suffix
    
    new_name = stem
    
    # 替换文本
    if replace:
        new_name = new_name.replace(replace[0], replace[1])
    
    # 添加前缀和后缀
    new_name = f"{prefix}{new_name}{suffix}"
    new_name = get_safe_filename(new_name)
    
    new_path = file_path.parent / f"{new_name}{ext}"
    
    if new_path == file_path:
        return None
    
    if dry_run:
        print(f"  [预览] {file_path.name} -> {new_path.name}")
    else:
        file_path.rename(new_path)
        print(f"  [完成] {file_path.name} -> {new_path.name}")
    
    return new_path


def main():
    parser = argparse.ArgumentParser(
        description="批量重命名文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument("directory", help="目标目录")
    parser.add_argument("--prefix", default="", help="添加前缀")
    parser.add_argument("--suffix", default="", help="添加后缀（在扩展名前）")
    parser.add_argument("--replace", help="替换文本，格式: old:new")
    parser.add_argument("--pattern", default="*", help="文件匹配模式，如 *.pdf")
    parser.add_argument("--dry-run", action="store_true", help="预览模式，不实际重命名")
    parser.add_argument("-r", "--recursive", action="store_true", help="递归处理子目录")
    
    args = parser.parse_args()
    
    directory = Path(args.directory)
    if not directory.is_dir():
        print(f"错误: {directory} 不是有效目录")
        sys.exit(1)
    
    replace = None
    if args.replace:
        parts = args.replace.split(":", 1)
        if len(parts) != 2:
            print("错误: --replace 格式应为 old:new")
            sys.exit(1)
        replace = (parts[0], parts[1])
    
    print(f"处理目录: {directory.absolute()}")
    if args.dry_run:
        print("⚠️  预览模式 (--dry-run)")
    print()
    
    count = 0
    for file_path in list_files(directory, args.pattern, args.recursive):
        if file_path.is_file():
            result = rename_file(
                file_path,
                prefix=args.prefix,
                suffix=args.suffix,
                replace=replace,
                dry_run=args.dry_run
            )
            if result:
                count += 1
    
    print()
    print(f"共处理 {count} 个文件")


if __name__ == "__main__":
    main()
