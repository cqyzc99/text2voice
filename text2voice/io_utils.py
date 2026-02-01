"""输入输出相关工具函数。"""

import sys
import time
from pathlib import Path


def load_text(args):
    """按优先级读取文本：命令行 > 文件 > stdin > input.txt。"""
    if args.text:
        return args.text
    if args.text_file:
        return Path(args.text_file).read_text(encoding="utf-8")
    if not sys.stdin.isatty():
        data = sys.stdin.read()
        if data.strip():
            return data
    default_path = Path("input.txt")
    if default_path.exists():
        return default_path.read_text(encoding="utf-8")
    return ""


def build_output_path(args, request_id):
    """生成单次请求的输出路径（默认 outputs/<model>_<request_id>.wav）。"""
    if args.output:
        path = Path(args.output)
    else:
        outputs_dir = Path("outputs")
        outputs_dir.mkdir(parents=True, exist_ok=True)
        stamp = request_id or str(int(time.time()))
        safe_model = args.model.replace("/", "_")
        path = outputs_dir / f"{safe_model}_{stamp}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def build_base_output_path(args, model, stamp):
    """生成多段合并时的最终输出文件路径。"""
    if args.output:
        path = Path(args.output)
    else:
        outputs_dir = Path("outputs")
        outputs_dir.mkdir(parents=True, exist_ok=True)
        safe_model = model.replace("/", "_")
        path = outputs_dir / f"{safe_model}_{stamp}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def build_part_path(base_path, index):
    """生成分段音频的临时文件路径（保存在 outputs/parts）。"""
    part_dir = base_path.parent / "parts"
    part_dir.mkdir(parents=True, exist_ok=True)
    suffix = base_path.suffix if base_path.suffix else ".wav"
    stem = base_path.stem if base_path.suffix else base_path.name
    return part_dir / f"{stem}_part{index:02d}{suffix}"
