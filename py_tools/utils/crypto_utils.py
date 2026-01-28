"""加密/解密工具函数

提供 AES 解密、TS 流处理等功能。
用于极客时间等加密视频的解密。
"""
from typing import Dict, List, Optional, Tuple

# TS 常量
TS_PACKET_SIZE = 188
TS_SYNC_BYTE = 0x47


def decrypt_pes_ecb(pes_data: bytes, key: bytes) -> bytes:
    """使用 AES-128-ECB 解密 PES payload
    
    参考 aliplayer-his.js：
    - 只解密 16 字节对齐的部分
    - 尾部不足 16 字节保持不变
    
    Args:
        pes_data: PES 数据
        key: 16 字节 AES 密钥
    
    Returns:
        解密后的数据
    """
    from Crypto.Cipher import AES
    
    if len(pes_data) < 16:
        return pes_data
    
    aligned_len = (len(pes_data) // 16) * 16
    to_decrypt = pes_data[:aligned_len]
    remainder = pes_data[aligned_len:]
    
    cipher = AES.new(key, AES.MODE_ECB)
    decrypted = cipher.decrypt(to_decrypt)
    
    return decrypted + remainder


def parse_pes_header_length(pes_data: bytes) -> int:
    """解析 PES header 长度
    
    PES 结构:
    - 3 bytes: start code prefix (00 00 01)
    - 1 byte: stream id
    - 2 bytes: PES packet length
    - 1 byte: flags 1
    - 1 byte: flags 2
    - 1 byte: PES header data length
    
    Args:
        pes_data: PES 数据
    
    Returns:
        完整 header 长度 (9 + header_data_length)
    """
    if len(pes_data) < 9:
        return 9
    
    header_data_length = pes_data[8]
    return 9 + header_data_length


def decrypt_ts_pes_level(ts_data: bytes, key: bytes) -> bytes:
    """在 PES 级别解密 TS 文件
    
    参考 aliplayer-his.js 的逻辑：
    1. 收集每个 PID 的完整 PES 数据（跨越多个 TS packet）
    2. 当遇到 PUSI=1 时，处理之前收集的完整 PES
    3. 在 _parsePES 中，去掉 PES header，对整个 payload 解密
    4. 将解密后的数据重新组装回 TS packet
    
    Args:
        ts_data: 原始 TS 数据
        key: AES 密钥
    
    Returns:
        解密后的 TS 数据
    """
    num_packets = len(ts_data) // TS_PACKET_SIZE
    output = bytearray(ts_data)
    
    # 收集 PES 数据
    pes_collectors: Dict[int, Dict] = {}
    
    # 存储解密后的 PES 数据
    decrypted_parts: Dict[int, bytes] = {}
    
    # 第一遍：收集 PES 并解密
    for i in range(num_packets):
        offset = i * TS_PACKET_SIZE
        packet = ts_data[offset:offset + TS_PACKET_SIZE]
        
        if packet[0] != TS_SYNC_BYTE:
            continue
        
        pid = ((packet[1] & 0x1F) << 8) | packet[2]
        pusi = (packet[1] & 0x40) != 0
        adaptation_field_control = (packet[3] & 0x30) >> 4
        
        # 计算 payload 偏移
        payload_offset = 4
        if adaptation_field_control in (2, 3):
            adaptation_length = packet[4]
            payload_offset = 5 + adaptation_length
        
        if payload_offset >= TS_PACKET_SIZE:
            continue
        
        if adaptation_field_control not in (1, 3):
            continue
        
        payload = packet[payload_offset:]
        
        # 检查是否是音视频 PES
        if pusi and len(payload) >= 4:
            if payload[0] == 0 and payload[1] == 0 and payload[2] == 1:
                stream_id = payload[3]
                if stream_id not in (0xE0, 0xC0, 0xBD):  # 视频, 音频, 私有流
                    continue
                
                # 处理之前的 PES
                if pid in pes_collectors and pes_collectors[pid]["data"]:
                    pes_data = pes_collectors[pid]
                    decrypted = _parse_and_decrypt_pes(pes_data, key)
                    if decrypted:
                        _distribute_decrypted_pes(decrypted, pes_data, decrypted_parts, pid)
                
                # 开始新的 PES
                pes_collectors[pid] = {
                    "data": bytearray(payload),
                    "packets": [(i, payload_offset, len(payload))],
                }
            else:
                if pid in pes_collectors:
                    pes_collectors[pid]["data"].extend(payload)
                    pes_collectors[pid]["packets"].append((i, payload_offset, len(payload)))
        else:
            if pid in pes_collectors:
                pes_collectors[pid]["data"].extend(payload)
                pes_collectors[pid]["packets"].append((i, payload_offset, len(payload)))
    
    # 处理最后的 PES
    for pid, pes_data in pes_collectors.items():
        if pes_data["data"]:
            decrypted = _parse_and_decrypt_pes(pes_data, key)
            if decrypted:
                _distribute_decrypted_pes(decrypted, pes_data, decrypted_parts, pid)
    
    # 第二遍：将解密数据写回
    for (packet_idx, payload_offset, payload_len), decrypted_payload in decrypted_parts.items():
        offset = packet_idx * TS_PACKET_SIZE + payload_offset
        output[offset:offset + payload_len] = decrypted_payload
    
    return bytes(output)


def _parse_and_decrypt_pes(pes_data: Dict, key: bytes) -> Optional[bytes]:
    """解析 PES 并解密 payload
    
    参考 aliplayer-his.js _parsePES 函数
    
    Args:
        pes_data: PES 数据字典
        key: AES 密钥
    
    Returns:
        解密后的数据，失败返回 None
    """
    data = bytes(pes_data["data"])
    
    if len(data) < 9:
        return None
    
    # 验证 PES 起始码
    if data[0] != 0 or data[1] != 0 or data[2] != 1:
        return None
    
    header_length = parse_pes_header_length(data)
    
    if header_length >= len(data):
        return None
    
    # 分离 header 和 payload
    pes_header = data[:header_length]
    pes_payload = data[header_length:]
    
    # 解密 payload
    decrypted_payload = decrypt_pes_ecb(pes_payload, key)
    
    return pes_header + decrypted_payload


def _distribute_decrypted_pes(
    decrypted: bytes,
    pes_data: Dict,
    decrypted_parts: Dict,
    pid: int,
) -> None:
    """将解密后的完整 PES payload 分配回各个 packet
    
    Args:
        decrypted: 解密后的数据
        pes_data: 原始 PES 数据信息
        decrypted_parts: 解密片段字典（输出）
        pid: PID
    """
    packets = pes_data["packets"]
    pos = 0
    
    for packet_idx, payload_offset, payload_len in packets:
        if pos >= len(decrypted):
            break
        
        chunk = decrypted[pos:pos + payload_len]
        if len(chunk) < payload_len:
            chunk = chunk + bytes(payload_len - len(chunk))
        
        decrypted_parts[(packet_idx, payload_offset, payload_len)] = chunk
        pos += payload_len


def download_and_decrypt_segment(
    url: str,
    key: bytes,
    headers: Dict[str, str],
    idx: int,
) -> Optional[bytes]:
    """下载并解密单个 segment
    
    Args:
        url: segment URL
        key: AES 密钥
        headers: HTTP 请求头
        idx: segment 索引（用于日志）
    
    Returns:
        解密后的数据，失败返回 None
    """
    import requests
    
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        ts_data = resp.content
        
        decrypted = decrypt_ts_pes_level(ts_data, key)
        return decrypted
    except Exception as e:
        print(f"Segment {idx} 下载失败: {e}")
        return None
