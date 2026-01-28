"""HTTP 请求工具函数

提供 HTTP 请求、Cookie 处理、签名等功能。
"""
import hashlib
import time
from typing import Any, Dict, List, Optional

import requests


def cookies_to_string(cookies: List[Dict[str, Any]]) -> str:
    """将 Cookie 列表转换为字符串格式
    
    Args:
        cookies: Cookie 字典列表，每个包含 name 和 value
    
    Returns:
        Cookie 字符串，格式: "name1=value1; name2=value2"
    """
    parts = []
    for cookie in cookies:
        name = cookie.get("name", "")
        value = cookie.get("value", "")
        if name:
            parts.append(f"{name}={value}")
    return "; ".join(parts)


def sign_xiaobaotong(params: Dict[str, Any], salt: str = "dbbc1dd37360b4084c3a69346e0ce2b2.") -> Dict[str, str]:
    """小报童 API 签名
    
    Args:
        params: 请求参数
        salt: 签名盐值
    
    Returns:
        包含 timestamp 和 sign 的字典
    """
    timestamp = str(int(time.time()))
    
    # 排序参数
    sorted_keys = sorted(params.keys())
    query_parts = []
    for key in sorted_keys:
        val = params[key]
        if val is not None:
            query_parts.append(f"{key}={val}")
    
    query_string = "&".join(query_parts)
    string_to_sign = f"{query_string}{salt}{timestamp}"
    sign = hashlib.md5(string_to_sign.encode("utf-8")).hexdigest()
    
    return {"timestamp": timestamp, "sign": sign}


def get_geekbang_headers(cookie: str, article_id: Optional[int] = None) -> Dict[str, str]:
    """构建极客时间请求头
    
    Args:
        cookie: Cookie 字符串
        article_id: 文章 ID（用于 Referer）
    
    Returns:
        请求头字典
    """
    headers = {
        "Cookie": cookie,
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Content-Type": "application/json",
        "Origin": "https://time.geekbang.org",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    if article_id:
        headers["Referer"] = f"https://time.geekbang.org/column/article/{article_id}"
    else:
        headers["Referer"] = "https://time.geekbang.org"
    return headers


def get_xiaobaotong_headers(params: Dict[str, Any], token: Optional[str] = None) -> Dict[str, str]:
    """构建小报童请求头
    
    Args:
        params: 请求参数
        token: Bearer Token
    
    Returns:
        请求头字典
    """
    sign_info = sign_xiaobaotong(params)
    
    headers = {
        "timestamp": sign_info["timestamp"],
        "api-key": "xiaobot_web",
        "app-version": "0.1",
        "sign": sign_info["sign"],
    }
    
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    return headers


def make_request(
    method: str,
    url: str,
    headers: Optional[Dict[str, str]] = None,
    params: Optional[Dict[str, Any]] = None,
    json_data: Optional[Dict[str, Any]] = None,
    timeout: int = 30,
    retries: int = 3,
) -> Optional[requests.Response]:
    """发送 HTTP 请求（带重试）
    
    Args:
        method: HTTP 方法 (GET, POST, etc.)
        url: 请求 URL
        headers: 请求头
        params: URL 参数
        json_data: JSON 请求体
        timeout: 超时时间（秒）
        retries: 重试次数
    
    Returns:
        Response 对象，失败返回 None
    """
    for attempt in range(retries):
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=json_data,
                timeout=timeout,
            )
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            if attempt == retries - 1:
                print(f"请求失败 ({url}): {e}")
                return None
            time.sleep(1 * (attempt + 1))  # 指数退避
    return None
