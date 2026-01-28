"""阿里云视频服务工具函数

提供阿里云 VOD API 签名和播放信息获取功能。
"""
import base64
import hashlib
import hmac
import json
import urllib.parse
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

import requests


def percent_encode(s: Any) -> str:
    """阿里云签名要求的 URL 编码"""
    res = urllib.parse.quote(str(s).encode("utf8"), "")
    res = res.replace("+", "%20").replace("*", "%2A").replace("%7E", "~")
    return res


def get_play_auth(
    class_id: int,
    article_id: int,
    cookie: str,
) -> Optional[Dict]:
    """获取极客时间播放凭证 (STS)
    
    Args:
        class_id: 课程 ID
        article_id: 文章 ID
        cookie: 极客时间 Cookie
    
    Returns:
        STS 凭证字典，包含 AccessKeyId, AccessKeySecret, SecurityToken, VideoMeta
    """
    url = "https://u.geekbang.org/serv/v1/video/play-auth"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Referer": f"https://u.geekbang.org/lesson/{class_id}?article={article_id}",
        "Content-Type": "application/json",
        "Cookie": cookie,
        "Origin": "https://u.geekbang.org",
    }
    
    payload = {"class_id": class_id, "article_id": article_id}
    
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        if resp.status_code != 200:
            return None
        
        data = resp.json()
        if data.get("code") != 0:
            return None
        
        play_auth_b64 = data["data"]["play_auth"]
        
        # 解码 Base64
        missing_padding = len(play_auth_b64) % 4
        if missing_padding:
            play_auth_b64 += "=" * (4 - missing_padding)
        play_auth_str = base64.b64decode(play_auth_b64).decode("utf-8")
        return json.loads(play_auth_str)
    except Exception:
        return None


def get_aliyun_play_info(
    sts_creds: Dict,
    preferred_quality: str = "HD",
    rand_b64: str = "",
) -> Optional[Dict]:
    """使用 STS 凭证获取阿里云 VOD 播放信息
    
    Args:
        sts_creds: STS 凭证字典
        preferred_quality: 优先画质 (HD, SD, LD)
        rand_b64: Rand 参数（可从 .geekbang_rand 读取）
    
    Returns:
        包含 url 和 quality 的字典
    """
    access_key_id = sts_creds["AccessKeyId"]
    access_key_secret = sts_creds["AccessKeySecret"]
    security_token = sts_creds["SecurityToken"]
    video_id = sts_creds["VideoMeta"]["VideoId"]
    auth_info = sts_creds.get("AuthInfo", "")
    
    # 构造公共参数
    params = {
        "Action": "GetPlayInfo",
        "Version": "2017-03-21",
        "Format": "JSON",
        "AccessKeyId": access_key_id,
        "SecurityToken": security_token,
        "SignatureMethod": "HMAC-SHA1",
        "SignatureVersion": "1.0",
        "SignatureNonce": str(uuid.uuid4()),
        "VideoId": video_id,
        "Channel": "HTML5",
        "PlayerVersion": "2.8.2",
        "StreamType": "video",
        "AuthTimeout": "7200",
        "PlayConfig": "{}",
        "ReAuthInfo": "{}",
        "Definition": "",
        "Formats": "",
        "ResultType": "Multiple",
    }
    
    if rand_b64:
        params["Rand"] = rand_b64
    if auth_info:
        params["AuthInfo"] = auth_info
    
    # 签名流程
    sorted_params = sorted(params.items())
    canonicalized_query_string = ""
    for k, v in sorted_params:
        canonicalized_query_string += "&" + percent_encode(k) + "=" + percent_encode(v)
    
    string_to_sign = "GET&%2F&" + percent_encode(canonicalized_query_string[1:])
    
    h = hmac.new(
        f"{access_key_secret}&".encode("utf-8"),
        string_to_sign.encode("utf-8"),
        hashlib.sha1,
    )
    signature = base64.b64encode(h.digest()).decode("utf-8")
    params["Signature"] = signature
    
    # 发送请求
    vod_url = "https://vod.cn-shanghai.aliyuncs.com/"
    try:
        resp = requests.get(vod_url, params=params, timeout=30)
        resp_data = resp.json()
        
        if "Code" in resp_data:
            return None
        
        play_list = resp_data.get("PlayInfoList", {}).get("PlayInfo", [])
        if not play_list:
            return None
        
        # 按质量优先级选择
        quality_priority = [preferred_quality, "HD", "SD", "LD"]
        
        for quality in quality_priority:
            for info in play_list:
                if info["Definition"] == quality:
                    return {"url": info["PlayURL"], "quality": quality}
        
        # 降级：返回第一个可用的
        if play_list:
            info = play_list[0]
            return {"url": info["PlayURL"], "quality": info["Definition"]}
        
        return None
    except Exception:
        return None
