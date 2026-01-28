#!/usr/bin/env python3
"""大视频分割工具

遍历目录查找大于指定大小的视频并分割成多个部分。

用法:
    uv run scripts/video_split.py ./videos                    # 默认 190MB 阈值
    uv run scripts/video_split.py ./videos --max-size 100     # 自定义阈值
    uv run scripts/video_split.py ./videos --dry-run          # 预览模式
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Tuple


def parse_filename(filename: str) -> Optional[Tuple[int, Optional[int], str, List[int]]]:
    """解析视频文件名
    
    格式示例：
    - 929970_5. 实现数据库查询工具.mp4 -> (929970, 5, "实现数据库查询工具", [])
    - 929970_5. 实现工具_part01.mp4 -> (929970, 5, "实现工具", [1])
    - 929970_5. 实现工具_part01_02.mp4 -> (929970, 5, "实现工具", [1, 2])
    
    Returns:
        (article_id, sequence_num, title, part_nums) 或 None
    """
    stem = Path(filename).stem
    
    # 提取 part 后缀
    part_nums = []
    part_pattern = r"_part(\d+)"
    while True:
        match = re.search(part_pattern + r"$", stem)
        if match:
            part_nums.insert(0, int(match.group(1)))
            stem = stem[: match.start()]
        else:
            break
    
    # 解析主文件名
    # 格式: article_id_seq. title 或 article_id. title
    match = re.match(r"(\d+)_?(\d+)?\.?\s*(.+)", stem)
    if not match:
        return None
    
    article_id = int(match.group(1))
    seq_num = int(match.group(2)) if match.group(2) else None
    title = match.group(3).strip()
    
    return article_id, seq_num, title, part_nums


def format_filename(
    article_id: int,
    sequence_num: Optional[int],
    title: str,
    part_nums: Optional[List[int]] = None,
) -> str:
    """格式化文件名"""
    if sequence_num is not None:
        base = f"{article_id}_{sequence_num}. {title}"
    else:
        base = f"{article_id}. {title}"
    
    if part_nums:
        parts_str = "_".join(f"{p:02d}" for p in part_nums)
        base = f"{base}_part{parts_str}"
    
    return f"{base}.mp4"


def get_video_duration(input_path: Path) -> float:
    """获取视频时长（秒）"""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(input_path),
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except Exception:
        return 0.0


def split_video_by_size(
    input_path: Path,
    max_size_mb: int = 200,
    dry_run: bool = False,
) -> List[Path]:
    """将视频按大小分割
    
    Args:
        input_path: 输入视频路径
        max_size_mb: 每个文件最大大小（MB）
        dry_run: 是否预览模式
    
    Returns:
        分割后的文件路径列表
    """
    file_size = input_path.stat().st_size
    max_size_bytes = max_size_mb * 1024 * 1024
    
    if file_size <= max_size_bytes:
        return []
    
    # 计算需要分割的份数
    num_parts = (file_size // max_size_bytes) + 1
    duration = get_video_duration(input_path)
    
    if duration <= 0:
        print(f"  ⚠️ 无法获取视频时长: {input_path}")
        return []
    
    segment_duration = duration / num_parts
    
    # 解析文件名
    parsed = parse_filename(input_path.name)
    if not parsed:
        print(f"  ⚠️ 无法解析文件名: {input_path.name}")
        return []
    
    article_id, seq_num, title, existing_parts = parsed
    
    output_files = []
    
    for i in range(num_parts):
        start_time = i * segment_duration
        new_parts = existing_parts + [i + 1]
        new_filename = format_filename(article_id, seq_num, title, new_parts)
        output_path = input_path.parent / new_filename
        
        if dry_run:
            print(f"  [预览] {input_path.name} -> {new_filename}")
            output_files.append(output_path)
        else:
            cmd = [
                "ffmpeg",
                "-y",
                "-i", str(input_path),
                "-ss", str(start_time),
                "-t", str(segment_duration),
                "-c", "copy",
                "-avoid_negative_ts", "make_zero",
                str(output_path),
            ]
            
            try:
                subprocess.run(cmd, capture_output=True, check=True)
                print(f"  ✅ {new_filename}")
                output_files.append(output_path)
            except subprocess.CalledProcessError as e:
                print(f"  ❌ 分割失败: {e}")
                return []
    
    # 删除原文件
    if not dry_run and output_files:
        input_path.unlink()
        print(f"  🗑️ 已删除原文件")
    
    return output_files


def main():
    parser = argparse.ArgumentParser(
        description="大视频分割工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("directory", type=Path, help="视频目录")
    parser.add_argument("--max-size", type=int, default=190, help="最大文件大小（MB），默认 190")
    parser.add_argument("--dry-run", action="store_true", help="预览模式，不实际分割")
    parser.add_argument("--pattern", default="*.mp4", help="文件匹配模式，默认 *.mp4")
    
    args = parser.parse_args()
    
    if not args.directory.is_dir():
        print(f"错误: {args.directory} 不是有效目录")
        return 1
    
    max_size_bytes = args.max_size * 1024 * 1024
    
    # 查找大文件
    video_files = sorted(args.directory.glob(args.pattern))
    large_files = [f for f in video_files if f.stat().st_size > max_size_bytes]
    
    print(f"扫描目录: {args.directory}")
    print(f"文件阈值: {args.max_size} MB")
    print(f"共 {len(video_files)} 个视频，{len(large_files)} 个超过阈值")
    
    if args.dry_run:
        print("\n⚠️ 预览模式")
    
    print()
    
    total_split = 0
    for file_path in large_files:
        size_mb = file_path.stat().st_size / (1024 * 1024)
        print(f"处理: {file_path.name} ({size_mb:.1f} MB)")
        
        result = split_video_by_size(file_path, args.max_size, args.dry_run)
        if result:
            total_split += 1
    
    print(f"\n完成: 分割了 {total_split} 个文件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
