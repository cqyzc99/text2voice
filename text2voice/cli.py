"""命令行入口逻辑。"""

import argparse
import os
import time

from .audio_utils import concat_wav_bytes
from .config import DEFAULT_MODEL, DEFAULT_VOICE, REGION_BASE_URLS
from .io_utils import (
    build_base_output_path,
    build_output_path,
    build_part_path,
    load_text,
)
from .api_client import request_tts
from .text_utils import (
    estimate_characters,
    estimate_tokens,
    normalize_language,
    normalize_region,
    split_text_to_chunks,
)


def main():
    """命令行入口。"""
    parser = argparse.ArgumentParser(
        description="Call the Qwen-TTS API and download the synthesized audio."
    )
    parser.add_argument("--text", help="Input text to synthesize.")
    parser.add_argument("--text-file", help="Path to a UTF-8 text file.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Model name.")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help="Voice name.")
    parser.add_argument(
        "--language-type",
        default="Auto",
        help="Language type: Auto, Chinese, English, German, Italian, Portuguese, "
        "Spanish, Japanese, Korean, French, Russian.",
    )
    parser.add_argument(
        "--region",
        default="beijing",
        help="API region: beijing or singapore (intl).",
    )
    parser.add_argument("--base-url", help="Override the API base URL.")
    parser.add_argument("--api-key", help="Override DASHSCOPE_API_KEY.")
    parser.add_argument(
        "--output",
        help="Output wav file path. Defaults to outputs/<model>_<request_id>.wav",
    )
    parser.add_argument("--timeout", type=int, default=60, help="HTTP timeout seconds.")
    args = parser.parse_args()

    # 读取文本并做基础校验
    text = load_text(args).strip()
    if not text:
        print("No input text provided. Use --text, --text-file, stdin, or input.txt.")
        return 2

    # API Key 读取：命令行优先，其次环境变量
    api_key = args.api_key or os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("Missing API key. Set DASHSCOPE_API_KEY or use --api-key.")
        return 2

    # 选择地域与 API 基址
    region = normalize_region(args.region)
    base_url = args.base_url or REGION_BASE_URLS.get(region)
    if not base_url:
        print(
            f"Unknown region '{args.region}'. Use beijing/singapore or set --base-url."
        )
        return 2

    # 模型 & 语言类型
    model = args.model.strip()
    language_type = normalize_language(args.language_type)

    # 根据模型类型决定输入上限与计量方法
    limit = None
    measure_func = None
    limit_label = None
    if model.lower().startswith("qwen3-tts-flash"):
        limit = 600
        measure_func = estimate_characters
        limit_label = "characters"
    elif model.lower().startswith("qwen-tts"):
        limit = 512
        measure_func = estimate_tokens
        limit_label = "tokens"

    # 超出限制则分块，否则直接单段
    if limit and measure_func and measure_func(text) > limit:
        chunks = split_text_to_chunks(text, limit, measure_func)
        if not chunks:
            print("Failed to split input text into chunks.")
            return 2
        print(
            f"Input exceeds limit; split into {len(chunks)} chunks (max {limit} {limit_label})."
        )
    else:
        chunks = [text]

    # 请求头
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    # 单段请求逻辑
    if len(chunks) == 1:
        try:
            result = request_tts(
                text=chunks[0],
                base_url=base_url,
                headers=headers,
                model=model,
                voice=args.voice,
                language_type=language_type,
                timeout=args.timeout,
            )
        except RuntimeError as exc:
            print(str(exc))
            return 1

        # 保存单个音频
        out_path = build_output_path(args, result["request_id"])
        out_path.write_bytes(result["audio_bytes"])

        print(f"Saved audio: {out_path}")
        if result["audio_url"]:
            print(f"Audio URL (valid for 24h): {result['audio_url']}")
        if result["expires_at"]:
            print(f"URL expires at (unix): {result['expires_at']}")
        return 0

    # 多段请求：逐段请求并合并
    base_stamp = str(int(time.time()))
    base_path = build_base_output_path(args, model, base_stamp)
    merged_bytes = []

    for idx, chunk in enumerate(chunks, 1):
        try:
            result = request_tts(
                text=chunk,
                base_url=base_url,
                headers=headers,
                model=model,
                voice=args.voice,
                language_type=language_type,
                timeout=args.timeout,
            )
        except RuntimeError as exc:
            print(f"Chunk {idx}/{len(chunks)} failed: {exc}")
            return 1

        # 保存分段文件，便于调试或复用
        part_path = build_part_path(base_path, idx)
        part_path.write_bytes(result["audio_bytes"])
        merged_bytes.append(result["audio_bytes"])
        print(f"Saved chunk {idx}/{len(chunks)}: {part_path}")

    # 合并所有分段 WAV
    try:
        concat_wav_bytes(merged_bytes, base_path)
    except ValueError as exc:
        print(f"Failed to merge WAV chunks: {exc}")
        return 1

    print(f"Saved merged audio: {base_path}")
    return 0
