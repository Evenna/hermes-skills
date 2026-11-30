#!/usr/bin/env python3
"""Generate TTS audio via Fish Audio API with voice cloning.

Produces per-segment MP3 files, concatenated audio.mp3, and subtitles.srt.

Usage:
    python3 gen_tts_fish.py script.txt --api-key YOUR_KEY --model-id MODEL_ID --out-dir tts/

    # First-time: create a cloned voice model
    python3 gen_tts_fish.py --create-clone reference.mp3 --api-key YOUR_KEY --name "My Voice"

Requirements:
    pip install requests
"""
import argparse
import os
import re
import sys
import time
import subprocess
import tempfile
from pathlib import Path

try:
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except ImportError:
    print("Error: pip install requests", file=sys.stderr)
    sys.exit(1)

FISH_API_BASE = "https://api.fish.audio"


def create_clone(reference_audio_path, api_key, name="Cloned Voice"):
    """Create a fast-clone voice model from a reference audio file.

    Args:
        reference_audio_path: Path to 25-35s mono audio (MP3/WAV)
        api_key: Fish Audio API key
        name: Model name

    Returns:
        model_id (str): The cloned model ID
    """
    # Step 1: Upload reference audio
    with open(reference_audio_path, "rb") as f:
        upload_resp = requests.post(
            f"{FISH_API_BASE}/v1/files",
            headers={"Authorization": f"Bearer {api_key}"},
            files={"file": f},
            verify=False,
        )
    upload_resp.raise_for_status()
    file_url = upload_resp.json()["urls"][0]
    print(f"  Uploaded reference audio: {file_url}")

    # Step 2: Create model with fast clone
    create_resp = requests.post(
        f"{FISH_API_BASE}/v1/tts/train",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "name": name,
            "train_mode": "fast",
            "audios": [file_url],
        },
        verify=False,
    )
    create_resp.raise_for_status()
    task = create_resp.json()
    task_id = task.get("_id") or task.get("task_id")
    print(f"  Clone task created: {task_id}")

    # Step 3: Poll for completion
    for _ in range(60):
        time.sleep(5)
        status_resp = requests.get(
            f"{FISH_API_BASE}/v1/tts/train/{task_id}",
            headers={"Authorization": f"Bearer {api_key}"},
            verify=False,
        )
        status_resp.raise_for_status()
        status_data = status_resp.json()
        status = status_data.get("status", "unknown")
        print(f"  Status: {status}")
        if status == "success" or status == "completed":
            model_id = status_data.get("model_id") or status_data.get("_id")
            print(f"\n=== Clone Complete ===")
            print(f"  Model ID: {model_id}")
            return model_id
        if status == "failed":
            print(f"  Error: {status_data}", file=sys.stderr)
            sys.exit(1)

    print("Timeout waiting for clone to complete", file=sys.stderr)
    sys.exit(1)


def generate_segment(text, model_id, api_key, out_path):
    """Generate TTS for a single text segment."""
    resp = requests.post(
        f"{FISH_API_BASE}/v1/tts",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "text": text,
            "model_id": model_id,
            "format": "mp3",
            "latency": "normal",
        },
        stream=True,
        verify=False,
    )
    resp.raise_for_status()
    with open(out_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)


def get_duration(path):
    """Get audio duration in seconds using ffprobe."""
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", path],
        capture_output=True, text=True,
    ).stdout
    m = re.search(r'"duration":\s*"([^"]+)"', out)
    return float(m.group(1)) if m else 0.0


def format_timestamp(seconds):
    """Format seconds as SRT timestamp: HH:MM:SS,mmm"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    parser = argparse.ArgumentParser(description="Generate TTS via Fish Audio API")
    parser.add_argument("script", nargs="?", help="Script file (one segment per line)")
    parser.add_argument("--api-key", required=False, help="Fish Audio API key (or set FISH_API_KEY env var)")
    parser.add_argument("--model-id", default="815d7399d115494ba8a868e393ff03af",
                        help="Fish Audio model ID (default: user's cloned voice)")
    parser.add_argument("--out-dir", default="tts", help="Output directory")
    parser.add_argument("--create-clone", help="Create a new cloned voice from reference audio")
    parser.add_argument("--name", default="Cloned Voice", help="Name for cloned model")
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("FISH_API_KEY")
    if not api_key:
        print("Error: --api-key or FISH_API_KEY env var required", file=sys.stderr)
        sys.exit(1)

    # Mode 1: Create clone
    if args.create_clone:
        model_id = create_clone(args.create_clone, api_key, args.name)
        print(f"\nUse this model ID: {model_id}")
        return

    # Mode 2: Generate TTS
    if not args.script:
        print("Error: script file required for TTS generation", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Read script segments
    segments = []
    with open(args.script, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                segments.append(line)

    print(f"Generating TTS for {len(segments)} segments...")

    # Generate each segment
    concat_lines = []
    srt_lines = []
    current_time = 0.0

    for i, text in enumerate(segments):
        seg_path = out_dir / f"seg_{i+1:03d}.mp3"
        print(f"  [{i+1:03d}/{len(segments)}] {text[:50]}...")
        generate_segment(text, args.model_id, api_key, str(seg_path))

        dur = get_duration(str(seg_path))
        start_ts = format_timestamp(current_time)
        end_ts = format_timestamp(current_time + dur)

        srt_lines.append(f"{i+1}")
        srt_lines.append(f"{start_ts} --> {end_ts}")
        srt_lines.append(text)
        srt_lines.append("")

        concat_lines.append(f"file 'seg_{i+1:03d}.mp3'")
        current_time += dur

    # Write concat list
    concat_path = out_dir / "concat.txt"
    concat_path.write_text("\n".join(concat_lines), encoding="utf-8")

    # Concatenate audio
    audio_path = out_dir / "audio.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_path), "-c", "copy", str(audio_path)
    ], check=True, capture_output=True)

    # Write SRT
    srt_path = out_dir / "subtitles.srt"
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    total_dur = get_duration(str(audio_path))
    print(f"\n=== TTS Complete ===")
    print(f"  Audio: {audio_path} ({total_dur:.1f}s)")
    print(f"  SRT:   {srt_path}")
    print(f"  Segments: {len(segments)}")


if __name__ == "__main__":
    main()
