"""文本处理与分段逻辑。"""

import re

from .config import LANGUAGE_CANONICAL


def normalize_language(value):
    """把用户输入的语言类型规整成官方允许的值。"""
    if value is None:
        return "Auto"
    key = value.strip().lower()
    return LANGUAGE_CANONICAL.get(key, value)


def normalize_region(value):
    """把用户输入的地域名称规整成内部 key。"""
    if value is None:
        return "beijing"
    key = value.strip().lower()
    if key in {"cn", "china", "cn-beijing", "beijing"}:
        return "beijing"
    if key in {"intl", "international", "sg", "singapore"}:
        return "singapore"
    return key


def is_cjk(codepoint):
    """判断是否为 CJK（中日韩汉字）区间字符。"""
    return (
        0x4E00 <= codepoint <= 0x9FFF
        or 0x3400 <= codepoint <= 0x4DBF
        or 0xF900 <= codepoint <= 0xFAFF
        or 0x20000 <= codepoint <= 0x2A6DF
        or 0x2A700 <= codepoint <= 0x2B73F
        or 0x2B740 <= codepoint <= 0x2B81F
        or 0x2B820 <= codepoint <= 0x2CEAF
        or 0x2CEB0 <= codepoint <= 0x2EBEF
    )


def estimate_characters(text):
    """估算 qwen3-tts-flash 的字符数（CJK 计 2，其它计 1）。"""
    count = 0
    for ch in text:
        count += 2 if is_cjk(ord(ch)) else 1
    return count


def estimate_tokens(text):
    """估算 qwen-tts 的 token 数（粗略近似）。"""
    cjk = sum(1 for ch in text if is_cjk(ord(ch)))
    non_cjk = len(text) - cjk
    # Rough heuristic: CJK ~ 1 token each, non-CJK ~ 4 chars per token.
    return cjk + max(1, non_cjk // 4) if text else 0


def split_sentences(text):
    """按中英文标点和换行切分句子（保留末尾标点）。"""
    pattern = re.compile(r"[^。！？；.!?;\n]+[。！？；.!?;\n]*\s*", re.UNICODE)
    sentences = [match.group(0) for match in pattern.finditer(text)]
    return [sentence for sentence in sentences if sentence.strip()]


def split_long_segment(segment, limit, measure_func):
    """当单句超过上限时，按字符硬切分为多段。"""
    parts = []
    current = ""
    for ch in segment:
        candidate = current + ch
        if current and measure_func(candidate) > limit:
            parts.append(current)
            current = ch
        else:
            current = candidate
        if current and measure_func(current) > limit:
            parts.append(current)
            current = ""
    if current:
        parts.append(current)
    return parts


def split_text_to_chunks(text, limit, measure_func):
    """
    将长文本切成多个不超过限制的块：
    - 优先按句子切分
    - 超长单句再做硬切分
    """
    sentences = split_sentences(text)
    if not sentences:
        return []
    chunks = []
    current = ""
    for sentence in sentences:
        if measure_func(sentence) > limit:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(split_long_segment(sentence, limit, measure_func))
            continue
        candidate = current + sentence
        if current and measure_func(candidate) > limit:
            chunks.append(current)
            current = sentence
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks
