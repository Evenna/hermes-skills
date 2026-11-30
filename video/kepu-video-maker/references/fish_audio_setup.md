# Fish Audio API Setup Guide

## Overview

Fish Audio provides TTS (text-to-speech) with voice cloning capabilities. The API supports both preset voices and custom cloned voices.

## API Key

1. Register at https://fish.audio
2. Get API key from the dashboard
3. Set as environment variable: `export FISH_API_KEY="your-key-here"`

## Voice Cloning (Fast Mode)

### Prepare Reference Audio

- Duration: 25-35 seconds of clean speech
- Format: MP3 or WAV
- Sample rate: 22050 Hz recommended
- Channels: Mono
- File size: ~200-300KB (trim large files to avoid upload timeouts)

Trim a longer audio file to 30s mono:
```bash
ffmpeg -y -i input.mp3 -t 30 -ac 1 -ar 22000 -b:a 96k output-30s.mp3
```

### Create Cloned Model

```python
import requests

API_KEY = "your-key"
BASE = "https://api.fish-audio.com"

# 1. Upload reference audio
with open("reference-30s.mp3", "rb") as f:
    resp = requests.post(
        f"{BASE}/v1/files",
        headers={"Authorization": f"Bearer {API_KEY}"},
        files={"file": f},
    )
file_url = resp.json()["urls"][0]

# 2. Create model (fast clone)
resp = requests.post(
    f"{BASE}/v1/tts/train",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    },
    json={
        "name": "My Cloned Voice",
        "train_mode": "fast",
        "audios": [file_url],
    },
)
task_id = resp.json()["_id"]

# 3. Poll for completion (usually 1-3 minutes)
import time
for _ in range(60):
    time.sleep(5)
    resp = requests.get(
        f"{BASE}/v1/tts/train/{task_id}",
        headers={"Authorization": f"Bearer {API_KEY}"},
    )
    data = resp.json()
    if data["status"] in ("success", "completed"):
        model_id = data.get("model_id") or data.get("_id")
        print(f"Model ID: {model_id}")
        break
```

## Generate TTS

```python
resp = requests.post(
    f"{BASE}/v1/tts",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    },
    json={
        "text": "Hello, this is a test.",
        "model_id": model_id,
        "format": "mp3",
        "latency": "normal",
    },
    stream=True,
)
with open("output.mp3", "wb") as f:
    for chunk in resp.iter_content(8192):
        f.write(chunk)
```

## Preset Voices (No Cloning Needed)

If you don't need a custom voice, use Fish Audio preset models. Browse available models at https://fish.audio. Common Chinese voice model IDs can be found on the platform.

## Pricing

- Fast clone training: minimal cost
- TTS generation: charged per character
- Check current pricing at https://fish.audio

## Troubleshooting

- **Upload timeout**: Trim reference audio to under 300KB
- **Clone quality**: Use 30s+ of clean, single-speaker audio without background noise
- **Rate limits**: Add small delays between TTS requests if hitting rate limits
- **SSML**: Not supported; use plain text with natural punctuation for pauses
