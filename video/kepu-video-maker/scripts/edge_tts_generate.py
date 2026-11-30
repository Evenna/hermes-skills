#!/usr/bin/env python3
"""
TTS + SRT subtitle generator using edge-tts (Microsoft Edge TTS, free, no API key).

Usage:
    python3 tts_generate.py --text <file.txt> --out-dir <output_dir> [--voice zh-CN-XiaoxiaoNeural] [--rate +0%]

Outputs:
    <out_dir>/audio.mp3          — TTS audio
    <out_dir>/subtitles.srt      — SRT subtitles generated from word boundaries
"""

import argparse
import asyncio
import edge_tts
import json
import re
import os
import sys
from pathlib import Path

DEFAULT_VOICE = "zh-CN-XiaoxiaoNeural"
MAX_CHARS_PER_LINE = 18


def format_timestamp(seconds: float) -> str:
    """Convert seconds to SRT timestamp format: HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def split_text_for_subtitles(text: str) -> list:
    """
    Split text into subtitle segments by sentence-ending punctuation.
    Returns list of (text, char_count) tuples.
    """
    # Normalize whitespace
    text = text.strip()
    
    # Split by sentence-ending punctuation, keeping the punctuation
    sentences = re.split(r'(?<=[。！？!?…\n])', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # Further split long sentences by commas
    segments = []
    for sent in sentences:
        if len(sent) <= MAX_CHARS_PER_LINE * 2:
            segments.append(sent)
        else:
            # Split by commas
            parts = re.split(r'(?<=[，,、；;])', sent)
            parts = [p.strip() for p in parts if p.strip()]
            current = ""
            for part in parts:
                if len(current) + len(part) <= MAX_CHARS_PER_LINE * 1.5:
                    current += part
                else:
                    if current:
                        segments.append(current)
                    current = part
            if current:
                segments.append(current)
    
    return segments


async def generate_tts_with_subtitles(text: str, voice: str, rate: str, 
                                       audio_path: str, srt_path: str):
    """Generate TTS audio and SRT subtitles using edge-tts SubMaker."""
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    submaker = edge_tts.SubMaker()
    
    audio_data = bytearray()
    
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            submaker.feed(chunk)
    
    # Write audio
    with open(audio_path, "wb") as f:
        f.write(audio_data)
    print(f"TTS audio written: {audio_path} ({len(audio_data)} bytes)")
    
    # Generate SRT from SubMaker
    srt_content = submaker.get_srt()
    
    if not srt_content or len(srt_content.strip()) < 10:
        # Fallback: generate subtitles by splitting text evenly across audio duration
        print("SubMaker returned empty, using fallback subtitle generation...")
        # Get audio duration via ffprobe
        import subprocess
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", audio_path],
            capture_output=True, text=True
        )
        info = json.loads(result.stdout)
        total_duration = float(info["format"]["duration"])
        
        segments = split_text_for_subtitles(text)
        srt_lines = []
        seg_duration = total_duration / len(segments) if segments else total_duration
        
        for i, seg in enumerate(segments):
            start = i * seg_duration
            end = (i + 1) * seg_duration if i < len(segments) - 1 else total_duration
            srt_lines.append(f"{i+1}")
            srt_lines.append(f"{format_timestamp(start)} --> {format_timestamp(end)}")
            srt_lines.append(seg)
            srt_lines.append("")
        
        srt_content = "\n".join(srt_lines)
    
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt_content)
    print(f"SRT subtitles written: {srt_path}")
    
    return len(audio_data)


def main():
    parser = argparse.ArgumentParser(description="Generate TTS audio and SRT subtitles from text")
    parser.add_argument("--text", required=True, help="Path to text file")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help=f"Voice name (default: {DEFAULT_VOICE})")
    parser.add_argument("--rate", default="+0%", help="Speech rate, e.g. +10%%, -10%% (default: +0%%)")
    args = parser.parse_args()

    with open(args.text, "r", encoding="utf-8") as f:
        text = f.read().strip()

    if not text:
        print("Error: text file is empty", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.out_dir, exist_ok=True)

    audio_path = os.path.join(args.out_dir, "audio.mp3")
    srt_path = os.path.join(args.out_dir, "subtitles.srt")

    print(f"Generating TTS with voice={args.voice}, rate={args.rate}...")
    print(f"Text length: {len(text)} chars")

    audio_size = asyncio.run(generate_tts_with_subtitles(
        text, args.voice, args.rate, audio_path, srt_path
    ))

    # Get duration
    import subprocess
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", audio_path],
        capture_output=True, text=True
    )
    info = json.loads(result.stdout)
    duration = float(info["format"]["duration"])
    
    # Count subtitle lines
    with open(srt_path, "r", encoding="utf-8") as f:
        srt_content = f.read()
    sub_count = srt_content.count(" --> ")

    print(f"\n=== TTS Summary ===")
    print(f"  Voice: {args.voice}")
    print(f"  Rate: {args.rate}")
    print(f"  Duration: {duration:.1f}s ({duration/60:.1f}min)")
    print(f"  Subtitle segments: {sub_count}")
    print(f"  Audio: {audio_path}")
    print(f"  Subtitles: {srt_path}")
    print(f"  B-roll clips needed: {int(duration / 5) + 1}")


if __name__ == "__main__":
    main()
