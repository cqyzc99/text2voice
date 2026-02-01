"""DashScope Qwen-TTS API 调用封装。"""

import base64

import requests


def coerce_status_code(value):
    """将 API 返回的 status_code 统一为 int（如果可转换）。"""
    if value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.isdigit():
            return int(stripped)
    return value


def request_tts(text, base_url, headers, model, voice, language_type, timeout):
    """调用 TTS 接口并返回音频字节 + 元数据。"""
    payload = {
        "model": model,
        "input": {
            "text": text,
            "voice": voice,
            "language_type": language_type,
        },
    }

    try:
        response = requests.post(base_url, json=payload, headers=headers, timeout=timeout)
    except requests.RequestException as exc:
        # 网络错误或超时
        raise RuntimeError(f"Request failed: {exc}") from exc

    try:
        data = response.json()
    except ValueError as exc:
        # 服务器返回非 JSON 内容
        raise RuntimeError(
            f"Non-JSON response (HTTP {response.status_code}): {response.text}"
        ) from exc

    if response.status_code != 200:
        # HTTP 层错误
        raise RuntimeError(f"HTTP {response.status_code}: {data}")

    # 业务层错误判断（DashScope 会在 JSON 里给 status_code/code/message）
    status_code = coerce_status_code(data.get("status_code"))
    error_code = data.get("code")
    error_message = data.get("message")
    if status_code not in (None, 200):
        raise RuntimeError(f"API error {error_code}: {error_message}")
    if status_code is None and (error_code or error_message):
        raise RuntimeError(f"API error {error_code}: {error_message}")

    output = data.get("output") or {}
    audio = output.get("audio") or {}
    audio_url = audio.get("url")
    audio_data = audio.get("data")

    if audio_url:
        # URL 下载（官方说明 URL 仅 24h 有效）
        try:
            with requests.get(audio_url, stream=True, timeout=timeout) as audio_resp:
                audio_resp.raise_for_status()
                audio_bytes = audio_resp.content
        except requests.RequestException as exc:
            raise RuntimeError(f"Audio download failed: {exc}") from exc
    elif audio_data:
        # 直接返回 base64 音频数据
        try:
            audio_bytes = base64.b64decode(audio_data)
        except ValueError as exc:
            raise RuntimeError(f"Failed to decode audio data: {exc}") from exc
    else:
        raise RuntimeError(f"No audio URL or data returned. Raw response: {data}")

    return {
        "audio_bytes": audio_bytes,
        "request_id": data.get("request_id"),
        "audio_url": audio_url,
        "expires_at": audio.get("expires_at"),
    }
