# 🛠️ Python 工具集 (py_tools)

学习资料处理的便捷工具集，使用 [uv](https://docs.astral.sh/uv/) 管理依赖。

## 📦 安装

```bash
cd py_tools

# 安装基础依赖
uv sync

# 按需安装特定模块的依赖
uv sync --extra pdf        # PDF 处理
uv sync --extra markdown   # Markdown 处理
uv sync --extra image      # 图片处理
uv sync --extra ocr        # OCR 文字识别
uv sync --extra translate  # 翻译工具

# 安装所有依赖
uv sync --extra all
```

## 🚀 使用方式

每个脚本都可以独立运行：

```bash
# 直接运行脚本
uv run python scripts/batch_rename.py ./docs --prefix "test_" --dry-run
```

## 📂 目录结构

```
py_tools/
├── pyproject.toml     # uv 项目配置
├── README.md          # 使用说明
├── scripts/           # 可独立运行的脚本
│   ├── batch_rename.py
│   └── ...
└── utils/             # 共享工具函数
    ├── file_utils.py
    └── text_utils.py
```

## 🔧 可用脚本

| 脚本 | 功能 | 所需依赖 |
|------|------|----------|
| `pdf_to_md.py` | PDF 转 Markdown | `--extra pdf` |
| `batch_rename.py` | 批量重命名文件 | 无 |
| `img_compress.py` | 图片批量压缩 | `--extra image` |

## ✨ 添加新脚本

1. 在 `scripts/` 中创建新文件
2. 使用以下模板：

```python
#!/usr/bin/env python3
"""脚本描述"""
import argparse

def main():
    parser = argparse.ArgumentParser(description="脚本描述")
    parser.add_argument("input", help="输入文件/目录")
    args = parser.parse_args()
    
    # 你的逻辑
    print(f"处理: {args.input}")

if __name__ == "__main__":
    main()
```
