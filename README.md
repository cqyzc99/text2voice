# qwen-tts-cli

Minimal CLI project for Alibaba Cloud Qwen TTS (DashScope) REST API.

## Setup

1) Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

2) Set your API key:

```bat
set DASHSCOPE_API_KEY=your_api_key_here
```

## Usage

```bash
python main.py --text "Hello from Qwen TTS."
```

Use a file or stdin:

```bash
python main.py --text-file input.txt
type input.txt | python main.py
```

Choose model, voice, and language:

```bash
python main.py --model qwen3-tts-flash --voice Cherry --language-type Auto
```

Switch region (API keys are region-specific):

```bash
python main.py --region singapore
```

Override output path:

```bash
python main.py --output outputs/hello.wav --text "Hello."
```

## Notes and limits (from official docs)

- qwen3-tts-flash max input: 600 characters (CJK counts as 2, others as 1).
- qwen-tts max input: 512 tokens.
- Streaming output is supported; streaming input is not supported.
- Output format is wav. Streaming output returns base64 PCM data.
- Sample rate is 24 kHz.
- Timestamps, voice cloning, and SSML are not supported.
- qwen3-tts-flash supports multiple languages; actual support varies by voice.
- qwen-tts supports Chinese (Mandarin/Beijing/Shanghai/Sichuan) and English.
- Audio URL in the response is valid for 24 hours; download it immediately.
- When the input exceeds model limits, this tool auto-splits on sentence boundaries and merges WAV chunks.

## Files

- `main.py`: CLI entry point.
- `text2voice/`: core package modules.
- `input.txt`: optional text input file.
- `outputs/`: created automatically for synthesized audio.
