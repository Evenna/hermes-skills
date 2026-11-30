#!/usr/bin/env python3
"""
Compose final video: B-roll clips + TTS audio + subtitles + BGM.

Uses Pillow-rendered subtitle PNG + ffmpeg overlay filter (no libass required).

Usage:
    python3 compose_video.py \
        --broll-dir <dir_with_mp4s> \
        --audio <audio.mp3> \
        --srt <subtitles.srt> \
        --out <output.mp4> \
        [--bgm <bgm.mp3>] \
        [--bgm-volume 0.03] \
        [--width 1080] [--height 1920]

Requires: ffmpeg, Pillow (pip install Pillow)
"""
import argparse
import os
import re
import subprocess
import sys
import json
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False


def get_audio_duration(audio_path: str) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", audio_path],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        sys.exit(1)
    return float(json.loads(result.stdout)["format"]["duration"])


def collect_broll_files(broll_dir: str) -> list:
    files = sorted(Path(broll_dir).glob("*.mp4"))
    files = [f for f in files if not f.name.startswith("final-")]
    return [str(f) for f in files]


def parse_srt(srt_path: str) -> list:
    """Returns list of (start_ms, end_ms, text) tuples."""
    text = Path(srt_path).read_text(encoding="utf-8")
    blocks = text.strip().split("\n\n")
    entries = []
    for block in blocks:
        lines = block.strip().split("\n")
        if len(lines) < 3:
            continue
        m = re.match(
            r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})",
            lines[1]
        )
        if not m:
            continue
        g = m.groups()
        start_ms = ((int(g[0])*60+int(g[1]))*60+int(g[2]))*1000+int(g[3])
        end_ms = ((int(g[4])*60+int(g[5]))*60+int(g[6]))*1000+int(g[7])
        entries.append((start_ms, end_ms, "\n".join(lines[2:]).strip()))
    return entries


def render_subtitle(text: str, width: int, height: int, font_size: int = 52, margin_bottom: int = 200):
    """Render subtitle with white block background + bold black Heiti text (burn_subtitles_v3.py style).
    
    Style: white square rectangle background, black bold STHeiti Medium text,
    pad_x=60, pad_y=40, auto line wrap at 85% width, strip trailing punctuation.
    """
    if not HAS_PILLOW:
        raise ImportError("Pillow is required for subtitle rendering. Install: pip install Pillow")

    PAD_X = 60
    PAD_Y = 40
    MAX_TEXT_WIDTH_RATIO = 0.85
    PUNCTUATION_TO_STRIP = "。，？！、，；：\"\"''（）【】《》"
    
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Load Heiti bold font
    font = None
    for fp in [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ]:
        try:
            font = ImageFont.truetype(fp, font_size)
            break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()

    # Strip trailing punctuation
    text = text.rstrip(PUNCTUATION_TO_STRIP)
    
    # Wrap text to fit within max width
    max_text_width = int(width * MAX_TEXT_WIDTH_RATIO)
    paragraphs = text.split("\n")
    lines = []
    for para in paragraphs:
        if not para.strip():
            continue
        chars = list(para)
        current_line = ""
        for ch in chars:
            test_line = current_line + ch
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] > max_text_width:
                if current_line:
                    lines.append(current_line)
                current_line = ch
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line)
    
    if not lines:
        return img

    line_heights = []
    line_widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_heights.append(bbox[3] - bbox[1])
        line_widths.append(bbox[2] - bbox[0])

    line_spacing = int(font_size * 0.35)
    text_block_height = sum(line_heights) + line_spacing * (len(lines) - 1)
    bar_width = max(line_widths) + PAD_X * 2
    bar_height = text_block_height + PAD_Y * 2
    if bar_width > width - 40:
        bar_width = width - 40

    bar_left = (width - bar_width) // 2
    bar_top = height - margin_bottom - bar_height
    if bar_top < 20:
        bar_top = 20

    # White block background
    draw.rectangle(
        [bar_left, bar_top, bar_left + bar_width, bar_top + bar_height],
        fill=(255, 255, 255, 255),
    )

    # Black bold text
    text_y = bar_top + PAD_Y
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        tx = (width - tw) // 2
        ty = text_y + sum(line_heights[:i]) + line_spacing * i
        draw.text(
            (tx, ty), line, font=font,
            fill=(0, 0, 0, 255),
            stroke_width=1,
            stroke_fill=(0, 0, 0, 255),
        )

    return img


def build_concat_list(clips: list, concat_path: str):
    with open(concat_path, "w", encoding="utf-8") as f:
        for mp4 in clips:
            safe = mp4.replace("'", r"'\''")
            f.write(f"file '{safe}'\n")


def run_compose(args):
    broll_files = collect_broll_files(args.broll_dir)
    if not broll_files:
        print(f"Error: no .mp4 files found in {args.broll_dir}", file=sys.stderr)
        sys.exit(1)
    print(f"Found {len(broll_files)} B-roll clips")

    audio_duration = get_audio_duration(args.audio)
    print(f"Audio duration: {audio_duration:.1f}s")

    entries = parse_srt(args.srt)
    if not entries:
        print(f"Error: no subtitle entries parsed from {args.srt}", file=sys.stderr)
        sys.exit(1)
    print(f"Found {len(entries)} subtitle entries")

    # Loop B-roll
    clips_needed = int(audio_duration / 5) + 2
    loops_needed = max(1, (clips_needed // len(broll_files)) + 1)
    all_clips = broll_files * loops_needed
    print(f"Will loop {loops_needed}x to fill {audio_duration:.1f}s")

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        concat_path = f.name
    build_concat_list(all_clips, concat_path)

    # Render subtitle PNGs
    W, H = args.width, args.height
    sub_dir = tempfile.mkdtemp(prefix="subs-")
    sub_pngs = []

    for i, (start_ms, end_ms, text) in enumerate(entries):
        png_path = os.path.join(sub_dir, f"{i:03d}.png")
        img = render_subtitle(text, W, H)
        img.save(png_path)
        sub_pngs.append({"path": png_path, "start": start_ms / 1000.0, "end": end_ms / 1000.0})
        print(f"  [{i}] {text[:40]} ({sub_pngs[-1]['start']:.1f}s-{sub_pngs[-1]['end']:.1f}s)")

    # Build ffmpeg command
    cmd = ["ffmpeg", "-y"]
    cmd.extend(["-f", "concat", "-safe", "0", "-i", concat_path])
    cmd.extend(["-i", args.audio])

    has_bgm = args.bgm and os.path.exists(args.bgm)
    if has_bgm:
        cmd.extend(["-i", args.bgm])

    for s in sub_pngs:
        cmd.extend(["-i", s["path"]])

    # filter_complex
    bgm_offset = 1 if has_bgm else 0
    sub_input_start = 2 + bgm_offset

    filter_parts = [f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[v0]"]

    for i, s in enumerate(sub_pngs):
        prev = f"v{i}"
        cur = f"v{i+1}"
        enable_expr = f"between(t\\,{s['start']:.3f}\\,{s['end']:.3f})"
        filter_parts.append(
            f"[{prev}][{sub_input_start + i}:v]overlay=0:0:enable='{enable_expr}'[{cur}]"
        )

    # Audio: mix BGM if provided
    if has_bgm:
        filter_parts.append(
            f"[1:a]volume=1.0[voice];"
            f"[2:a]volume={args.bgm_volume}[bgm];"
            f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition=0[aout]"
        )

    filter_complex = ";".join(filter_parts)
    cmd.extend(["-filter_complex", filter_complex])

    final_video = f"v{len(sub_pngs)}"
    if has_bgm:
        cmd.extend(["-map", f"[{final_video}]", "-map", "[aout]"])
    else:
        cmd.extend(["-map", f"[{final_video}]", "-map", "1:a"])

    cmd.extend([
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-t", str(audio_duration + 0.5),
        args.out,
    ])

    print(f"\nRunning ffmpeg ({2+bgm_offset+len(sub_pngs)} inputs)...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ffmpeg failed:\n{result.stderr[-2000:]}", file=sys.stderr)
        sys.exit(1)

    os.unlink(concat_path)

    if os.path.exists(args.out):
        size_mb = os.path.getsize(args.out) / (1024*1024)
        print(f"\n=== Video Composed ===")
        print(f"  File: {args.out}")
        print(f"  Size: {size_mb:.1f} MB")
        print(f"  Duration: {audio_duration:.1f}s")
        print(f"  Resolution: {W}x{H}")
        print(f"  B-roll clips: {len(broll_files)} (looped {loops_needed}x)")
        print(f"  BGM: {'yes' if has_bgm else 'no'}")
        print(f"  Subtitles: {len(sub_pngs)} entries (Pillow rendered)")
    else:
        print("Error: output not created", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Compose final video from B-roll + TTS + subtitles + BGM")
    parser.add_argument("--broll-dir", required=True)
    parser.add_argument("--audio", required=True)
    parser.add_argument("--srt", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--bgm", default=None)
    parser.add_argument("--bgm-volume", type=float, default=0.03)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    args = parser.parse_args()

    for label, path in [("B-roll dir", args.broll_dir), ("Audio", args.audio), ("SRT", args.srt)]:
        if not os.path.exists(path):
            print(f"Error: {label} not found: {path}", file=sys.stderr)
            sys.exit(1)

    run_compose(args)


if __name__ == "__main__":
    main()
