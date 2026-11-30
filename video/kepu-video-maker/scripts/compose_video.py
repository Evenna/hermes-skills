#!/usr/bin/env python3
"""Compose final video: B-roll images/clips + voiceover audio + subtitle overlays.

Two modes:
  A) IMAGE mode (default): Static images → timed clips → concat → subtitle overlay.
     Uses an IMAGE_MAP to assign each SRT entry to an image. Best for collage
     B-roll and diagrams where each image is a static frame.
  B) B-ROLL mode (--broll-list): Pre-rendered B-roll video clips → trim/extend
     to segment durations → concat → subtitle overlay.

The audio input can be any format ffmpeg supports (WAV, MP3, etc.).
The SRT should be sentence-level (gen_tts_local.py produces this by default).

Usage (IMAGE mode):
    python3 compose_video.py \
        --images-dir images/ \
        --audio tts/full_audio.wav \
        --srt tts/subtitles.srt \
        --out output/composed.mp4 \
        --image-map "01-hook.png*4,02-what-is-it.png*5,..."

Usage (B-ROLL mode):
    python3 compose_video.py \
        --broll-list broll-list.txt \
        --audio tts/full_audio.wav \
        --srt tts/subtitles.srt \
        --out output/composed.mp4 \
        --auto-segments
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# Import subtitle renderer
sys.path.insert(0, os.path.dirname(__file__))
from burn_subtitles import render_subtitle, parse_srt

# === EDIT THIS: Image-to-SRT mapping (IMAGE mode only) ===
# Format: "image.png*N" where N is the number of SRT entries for this image.
# The total must match the number of SRT entries.
# Leave empty to auto-assign: one image per SRT entry (1:1 mapping).
IMAGE_MAP_SPEC = ""


def parse_image_map(spec, images_dir, num_srt_entries):
    """Parse image map spec into list of image paths.

    Format: "01-hook.png*4,02-what-is-it.png*5,03-three-models.png*6"
    Returns: list of image paths, one per SRT entry.
    """
    if not spec:
        # Auto-assign: each SRT entry gets its own image
        # This only works if you have exactly one image per SRT entry
        print(f"Warning: no --image-map provided. Each SRT entry needs its own image.")
        return []

    entries = []
    for part in spec.split(","):
        part = part.strip()
        if "*" in part:
            fname, count = part.rsplit("*", 1)
            fname = fname.strip()
            count = int(count.strip())
        else:
            fname = part.strip()
            count = 1
        img_path = os.path.join(images_dir, fname)
        if not os.path.exists(img_path):
            print(f"Warning: image not found: {img_path}", file=sys.stderr)
        entries.extend([img_path] * count)

    if len(entries) != num_srt_entries:
        print(
            f"Error: image map has {len(entries)} entries but SRT has {num_srt_entries} entries.",
            file=sys.stderr,
        )
        print("Hint: after split_sentences.py, SRT entries increase. Update --image-map counts.", file=sys.stderr)
        sys.exit(1)

    return entries


def get_src_duration(path):
    """Get video duration in seconds using ffprobe."""
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", path],
        capture_output=True, text=True,
    ).stdout
    m = re.search(r'"duration":\s*"([^"]+)"', out)
    return float(m.group(1)) if m else 5.0


def auto_detect_segments(srt_path, num_broll):
    """Auto-detect segment boundaries from SRT file, distributing B-roll evenly."""
    entries = parse_srt(srt_path)
    if not entries:
        print("Error: no SRT entries found", file=sys.stderr)
        sys.exit(1)

    total_dur = entries[-1][1] / 1000.0
    seg_dur = total_dur / num_broll

    segments = []
    for i in range(num_broll):
        start = i * seg_dur
        dur = seg_dur
        segments.append((start, dur, i, f"segment-{i+1:02d}"))

    return segments


def compose_from_images(args, entries):
    """IMAGE mode: compose from static images."""
    W, H = args.width, args.height
    image_map = parse_image_map(args.image_map, args.images_dir, len(entries))
    total_dur = entries[-1][1] / 1000.0
    print(f"IMAGE mode: {len(entries)} SRT entries, {len(set(image_map))} unique images, {total_dur:.1f}s")

    # Render subtitle PNGs
    sub_dir = tempfile.mkdtemp(prefix="subs-")
    sub_data = []
    cmd = ["ffmpeg", "-y"]

    for i, (start_ms, end_ms, text) in enumerate(entries):
        # Image input (looped for this entry's duration)
        dur = (end_ms - start_ms) / 1000.0
        cmd.extend(["-loop", "1", "-t", f"{dur:.3f}", "-i", image_map[i]])

    n_imgs = len(entries)
    audio_idx = n_imgs
    cmd.extend(["-i", args.audio])

    for i, (start_ms, end_ms, text) in enumerate(entries):
        png_path = os.path.join(sub_dir, f"sub_{i:03d}.png")
        img = render_subtitle(text, W, H, font_size=args.font_size, margin_bottom=args.margin_bottom)
        img.save(png_path)
        cmd.extend(["-i", png_path])
        sub_data.append({
            "path": png_path,
            "start": start_ms / 1000.0,
            "end": end_ms / 1000.0,
        })

    print(f"Rendered {len(sub_data)} subtitle PNGs")

    # Build filter_complex
    filters = []

    # Scale/pad each image to 1080x1920
    for i in range(n_imgs):
        filters.append(
            f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},format=yuv420p[s{i}]"
        )

    # Concatenate
    concat_inputs = "".join(f"[s{i}]" for i in range(n_imgs))
    filters.append(f"{concat_inputs}concat=n={n_imgs}:v=1:a=0[v0]")

    # Overlay subtitle PNGs
    for i, sd in enumerate(sub_data):
        prev = f"v{i}"
        cur = f"v{i+1}"
        enable = f"between(t\\,{sd['start']:.3f}\\,{sd['end']:.3f})"
        sub_input_idx = audio_idx + 1 + i
        filters.append(f"[{prev}][{sub_input_idx}:v]overlay=0:0:enable='{enable}'[{cur}]")

    return _run_ffmpeg(cmd, filters, audio_idx, total_dur, len(sub_data), args, W, H)


def compose_from_broll(args, broll_files, entries):
    """B-ROLL mode: compose from pre-rendered B-roll video clips."""
    W, H = args.width, args.height
    num_broll = len(broll_files)

    if args.auto_segments:
        segments = auto_detect_segments(args.srt, num_broll)
    else:
        print("Error: --auto-segments required for B-ROLL mode", file=sys.stderr)
        sys.exit(1)

    TOTAL_DUR = sum(d for _, d, _, _ in segments)
    print(f"B-ROLL mode: {num_broll} clips, {len(entries)} SRT entries, {TOTAL_DUR:.1f}s")

    # Render subtitle PNGs
    sub_dir = tempfile.mkdtemp(prefix="subs-")
    sub_data = []
    cmd = ["ffmpeg", "-y"]

    for bf in broll_files:
        cmd.extend(["-i", bf])
    cmd.extend(["-i", args.audio])

    for i, (start_ms, end_ms, text) in enumerate(entries):
        png_path = os.path.join(sub_dir, f"sub_{i:03d}.png")
        img = render_subtitle(text, W, H, font_size=args.font_size, margin_bottom=args.margin_bottom)
        img.save(png_path)
        cmd.extend(["-i", png_path])
        sub_data.append({
            "path": png_path,
            "start": start_ms / 1000.0,
            "end": end_ms / 1000.0,
        })

    print(f"Rendered {len(sub_data)} subtitle PNGs")

    filters = []
    trimmed_labels = []

    for i, (_, dur_needed, broll_idx, desc) in enumerate(segments):
        src_dur = get_src_duration(broll_files[broll_idx])
        label = f"t{i}"

        if src_dur >= dur_needed:
            filters.append(f"[{broll_idx}:v]trim=duration={dur_needed:.6f},setpts=PTS-STARTPTS[{label}]")
            print(f"  [{i:02d}] {desc}: trim to {dur_needed:.2f}s (src={src_dur:.2f}s)")
        else:
            freeze_dur = dur_needed - src_dur
            filters.append(
                f"[{broll_idx}:v]tpad=stop_mode=clone:stop_duration={freeze_dur:.6f}:start_duration=0[{label}]"
            )
            print(f"  [{i:02d}] {desc}: freeze {freeze_dur:.2f}s (need {dur_needed:.2f}s, src={src_dur:.2f}s)")
        trimmed_labels.append(label)

    concat_inputs = "".join(f"[{l}]" for l in trimmed_labels)
    filters.append(f"{concat_inputs}concat=n={num_broll}:v=1:a=0[bg]")

    filters.append(
        f"[bg]scale={W}:{H}:force_original_aspect_ratio=decrease,"
        f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black[v0]"
    )

    for i, sd in enumerate(sub_data):
        prev = f"v{i}"
        cur = f"v{i+1}"
        enable = f"between(t\\,{sd['start']:.3f}\\,{sd['end']:.3f})"
        sub_input_idx = num_broll + 1 + i
        filters.append(f"[{prev}][{sub_input_idx}:v]overlay=0:0:enable='{enable}'[{cur}]")

    return _run_ffmpeg(cmd, filters, num_broll, TOTAL_DUR, len(sub_data), args, W, H)


def _run_ffmpeg(cmd, filters, audio_idx, total_dur, num_subs, args, W, H):
    """Execute ffmpeg with the built filter graph."""
    final_vid = f"v{num_subs}"
    cmd.extend(["-filter_complex", ";".join(filters)])
    cmd.extend(["-map", f"[{final_vid}]", "-map", f"{audio_idx}:a"])
    cmd.extend(["-c:v", "libx264", "-preset", "medium", "-crf", "20"])
    cmd.extend(["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"])
    cmd.extend(["-shortest", "-t", f"{total_dur:.3f}", args.out])

    print(f"\nRunning ffmpeg ({len(filters)} filter stages)...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"ffmpeg failed:\n{result.stderr[-3000:]}", file=sys.stderr)
        sys.exit(1)

    if os.path.exists(args.out):
        size_mb = os.path.getsize(args.out) / (1024 * 1024)
        print(f"\n=== Composition Complete ===")
        print(f"  {args.out}")
        print(f"  {size_mb:.1f} MB, {total_dur:.1f}s, {W}x{H}")
    else:
        print("Error: output not created", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Compose video with B-roll + audio + subtitles")
    parser.add_argument("--broll-list", help="Text file listing B-roll video clip paths (B-ROLL mode)")
    parser.add_argument("--images-dir", help="Directory containing B-roll images (IMAGE mode)")
    parser.add_argument("--image-map", default=IMAGE_MAP_SPEC,
                        help='Image-to-SRT mapping: "img1.png*4,img2.png*5,..." (IMAGE mode)')
    parser.add_argument("--audio", required=True, help="Voiceover audio file (MP3)")
    parser.add_argument("--srt", required=True, help="SRT subtitle file (use sentence-level SRT)")
    parser.add_argument("--out", required=True, help="Output video path")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--font-size", type=int, default=52)
    parser.add_argument("--margin-bottom", type=int, default=300)
    parser.add_argument("--auto-segments", action="store_true",
                        help="Auto-detect segment boundaries from SRT (B-ROLL mode)")
    args = parser.parse_args()

    entries = parse_srt(args.srt)
    print(f"Parsed {len(entries)} SRT entries")

    if args.broll_list:
        list_dir = Path(args.broll_list).parent.resolve()
        with open(args.broll_list) as f:
            broll_files = [str(list_dir / l.strip()) for l in f if l.strip() and not l.strip().startswith("#")]
        compose_from_broll(args, broll_files, entries)
    elif args.images_dir:
        compose_from_images(args, entries)
    else:
        print("Error: --images-dir (IMAGE mode) or --broll-list (B-ROLL mode) required", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()