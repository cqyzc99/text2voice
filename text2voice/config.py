"""
配置与常量。
"""

# 默认模型与音色
DEFAULT_MODEL = "qwen3-tts-flash"
DEFAULT_VOICE = "Aiden"

# 不同地域的 API 地址（北京/新加坡）
REGION_BASE_URLS = {
    "beijing": "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    "singapore": "https://dashscope-intl.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
}

# 语言选项规范化映射
LANGUAGE_CANONICAL = {
    "auto": "Auto",
    "chinese": "Chinese",
    "english": "English",
    "german": "German",
    "italian": "Italian",
    "portuguese": "Portuguese",
    "spanish": "Spanish",
    "japanese": "Japanese",
    "korean": "Korean",
    "french": "French",
    "russian": "Russian",
}
