"""
Qwen TTS CLI
------------
功能概览：
1) 读取文本（命令行/文件/stdin/input.txt）
2) 根据模型限制自动分句与分块
3) 调用 Qwen-TTS 接口获取音频
4) 下载/解码音频并保存
5) 多段 WAV 顺序拼接成最终文件
"""

from text2voice.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
