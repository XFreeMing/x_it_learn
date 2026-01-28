# 🛠️ Python 工具集 (py_tools)

学习资料处理的便捷工具集，使用 [uv](https://docs.astral.sh/uv/) 管理依赖。

## 📦 安装

```bash
cd py_tools

# 安装基础依赖
uv sync

# 按需安装特定功能
uv sync --extra markdown     # HTML/Markdown 处理
uv sync --extra geekbang     # 极客时间下载
uv sync --extra xiaobaotong  # 小报童下载
uv sync --extra all          # 全部功能
```

## 🚀 可用脚本

| 脚本 | 功能 | 所需依赖 |
|------|------|----------|
| `batch_rename.py` | 批量重命名文件 | 无 |
| `html_to_md.py` | HTML 转 Markdown | `--extra markdown` |
| `geekbang_article.py` | 极客时间文章下载 | `--extra geekbang` |
| `geekbang_video.py` | 极客时间视频下载 | `--extra geekbang` + ffmpeg |
| `xiaobaotong.py` | 小报童文章下载 | `--extra xiaobaotong` |
| `video_split.py` | 大视频分割 | ffmpeg |

## 📖 使用示例

### HTML 转 Markdown

```bash
# 单文件转换
uv run scripts/html_to_md.py input.html

# 按章节分割
uv run scripts/html_to_md.py input.html --chapters
```

### 极客时间文章下载

```bash
# 设置环境变量
export GEEKBANG_COOKIE="your_cookie_here"
export GEEKBANG_CID="123456"

# 运行下载
uv run scripts/geekbang_article.py

# 或使用命令行参数
uv run scripts/geekbang_article.py --cid 123456 --name "课程名"
```

### 极客时间视频下载

```bash
# 需要先准备 .geekbang_videos.json 数据库文件
# 使用 Playwright 自动获取 Cookie

# 下载所有视频
uv run scripts/geekbang_video.py

# 只下载指定课程
uv run scripts/geekbang_video.py --class-id 812

# 只下载指定文章
uv run scripts/geekbang_video.py --article-id 935599
```

### 小报童文章下载

```bash
# 设置环境变量
export XIAOBAOTONG_AUTH="your_token_here"

# 运行下载
uv run scripts/xiaobaotong.py --paper LinWai
```

### 视频分割

```bash
# 分割大于 190MB 的视频
uv run scripts/video_split.py ./videos

# 预览模式
uv run scripts/video_split.py ./videos --dry-run
```

### 批量重命名

```bash
uv run scripts/batch_rename.py ./docs --prefix "2024_" --dry-run
```

## 📂 目录结构

```
py_tools/
├── pyproject.toml     # uv 项目配置
├── README.md          # 使用说明
├── scripts/           # 可独立运行的脚本
│   ├── batch_rename.py
│   ├── html_to_md.py
│   ├── geekbang_article.py
│   ├── xiaobaotong.py
│   └── video_split.py
├── utils/             # 共享工具库
│   ├── file_utils.py
│   ├── text_utils.py
│   ├── http_utils.py
│   ├── html_utils.py
│   └── crypto_utils.py
└── resources/         # 静态资源
    └── template.html
```

## ✨ 添加新脚本

在 `scripts/` 中创建新文件，使用以下模板：

```python
#!/usr/bin/env python3
"""脚本描述"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils import make_request, safe_filename  # 按需导入


def main():
    parser = argparse.ArgumentParser(description="脚本描述")
    parser.add_argument("input", help="输入文件/目录")
    args = parser.parse_args()
    
    # 你的逻辑
    print(f"处理: {args.input}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```
