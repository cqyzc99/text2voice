"""音频处理相关工具。"""

import io
import wave


def concat_wav_bytes(chunks, out_path):
    """把多个 WAV 字节流按顺序拼接为一个 WAV 文件。"""
    if not chunks:
        raise ValueError("No audio chunks to merge.")
    with out_path.open("wb") as fh:
        with wave.open(fh, "wb") as out_wav:
            params_set = False
            for idx, chunk in enumerate(chunks, 1):
                with wave.open(io.BytesIO(chunk), "rb") as in_wav:
                    if not params_set:
                        # 首段决定输出 WAV 的参数（声道数/采样宽度/采样率）
                        out_wav.setnchannels(in_wav.getnchannels())
                        out_wav.setsampwidth(in_wav.getsampwidth())
                        out_wav.setframerate(in_wav.getframerate())
                        params_set = True
                    else:
                        # 其余片段必须与首段参数一致，否则无法无损拼接
                        if (
                            in_wav.getnchannels() != out_wav.getnchannels()
                            or in_wav.getsampwidth() != out_wav.getsampwidth()
                            or in_wav.getframerate() != out_wav.getframerate()
                        ):
                            raise ValueError(
                                f"Chunk {idx} has mismatched WAV parameters."
                            )
                    out_wav.writeframes(in_wav.readframes(in_wav.getnframes()))
