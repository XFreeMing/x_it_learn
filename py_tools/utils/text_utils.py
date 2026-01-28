"""文本处理工具函数"""
import re


def clean_text(text: str) -> str:
    """清理文本：去除多余空白、统一换行"""
    # 统一换行符
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    # 去除多余空行（保留最多一个空行）
    text = re.sub(r'\n{3,}', '\n\n', text)
    # 去除行尾空格
    text = '\n'.join(line.rstrip() for line in text.split('\n'))
    return text.strip()


def extract_text(html: str) -> str:
    """从 HTML 中提取纯文本（简易版）"""
    # 移除 script 和 style 标签
    text = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', html, flags=re.DOTALL | re.IGNORECASE)
    # 移除 HTML 标签
    text = re.sub(r'<[^>]+>', ' ', text)
    # 解码常见 HTML 实体
    text = text.replace('&nbsp;', ' ').replace('&amp;', '&')
    text = text.replace('&lt;', '<').replace('&gt;', '>')
    return clean_text(text)


def truncate(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """截断文本到指定长度"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix
