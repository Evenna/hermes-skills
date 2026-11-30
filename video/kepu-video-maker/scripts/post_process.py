#!/usr/bin/env python3
"""Post-process composed video: audio enhancement, BGM mixing, speed adjustment, final export.

Combines stages 7-10 of the video pipeline into one script.

Features:
  - Voice enhancement: highpass, noise reduction, EQ, compression
  - BGM mixing: loop, fade, volume control
  - Speed adjustment: 1.5x default, recalculates BGM fade timing
  - All-in-one mode: enhancement + BGM + speed in a single ffmpeg pass

Usage:
  # Speed only
  python3 post_process.py composed.mp4 --speed 1.5 --out final.mp4

  # Enhancement + BGM
  python3 post_process.py composed.mp4 --bgm bgm.mp3 --bgm-volume 0.19 --out final.mp4

  # Full pipeline (recommended)
  python3 post_process.py composed.mp4 --bgm bgm.mp3 --speed 1.5 --bgm-volume 0.19 --out final.mp4

  # Enhancement only (no BGM, no speed)
  python3 post_process.py composed.mp4 --enhance --out enhanced.mp4

BGM sources:
  - Bensound: https://www.bensound.com/bensound-music/bensound-creativeminds.mp3
  - Pixabay Music: free under Pixabay license
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile


def get_duration(path):
    """Get duration in seconds using ffprobe."""
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", path],
        capture_output=True, text=True,
    ).stdout
    m = re.search(r'"duration":\s*"([^"]+)"', out)
    return float(m.group(1)) if m else 0.0


def process_video(args):
    """Run the post-processing pipeline."""
    speed = args.speed
    bgm = args.bgm
    bgm_volume = args.bgm_volume
    enhance = args.enhance
    out = args.out

    # If bgm is provided, always enable enhancement (voice clarity needed for mixing)
    if bgm:
        enhance = True

    dur = get_duration(args.input)
    new_dur = dur / speed

    if bgm:
        # Full pipeline: enhancement + BGM + speed
        fade_out_start = new_dur - 2.5
        if fade_out_start < 0:
            fade_out_start = 0.5

        cmd = [
            "ffmpeg", "-y",
            "-i", args.input,
            "-stream_loop", "-1", "-i", bgm,
            "-filter_complex",
            (
                f"[0:v]setpts=PTS/{speed}[vout];"
                f"[0:a]highpass=f=100,afftdn=nr=15,"
                f"equalizer=f=2500:t=h:width=2000:g=4,"
                f"equalizer=f=5000:t=h:width=2000:g=2,"
                f"bass=g=-3,treble=g=3,"
                f"acompressor=threshold=-18dB:ratio=2.5:attack=3:release=50,"
                f"atempo={speed}[voice];"
                f"[1:a]loudnorm=I=-26:TP=-1.5:LRA=11,volume={bgm_volume},atempo={speed},"
                f"afade=t=in:st=0:d=1,"
                f"afade=t=out:st={fade_out_start:.1f}:d=2[bgm];"
                f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]"
            ),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
            out,
        ]
    elif enhance:
        # Enhancement + speed (no BGM)
        cmd = [
            "ffmpeg", "-y",
            "-i", args.input,
            "-filter_complex",
            (
                f"[0:v]setpts=PTS/{speed}[vout];"
                f"[0:a]highpass=f=100,afftdn=nr=15,"
                f"equalizer=f=2500:t=h:width=2000:g=4,"
                f"equalizer=f=5000:t=h:width=2000:g=2,"
                f"bass=g=-3,treble=g=3,"
                f"acompressor=threshold=-18dB:ratio=2.5:attack=3:release=50,"
                f"atempo={speed}[aout]"
            ),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k",
            out,
        ]
    else:
        # Speed only (no enhancement, no BGM)
        cmd = [
            "ffmpeg", "-y",
            "-i", args.input,
            "-filter_complex",
            f"[0:v]setpts=PTS/{speed}[vout];[0:a]atempo={speed}[aout]",
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k",
            out,
        ]

    print(f"Input: {args.input} ({dur:.1f}s)")
    print(f"Speed: {speed}x → {new_dur:.1f}s")
    if bgm:
        print(f"BGM: {bgm} at {bgm_volume*100:.0f}% volume")
    if enhance:
        print(f"Enhancement: yes")
    print(f"\nRunning ffmpeg...")

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"ffmpeg failed:\n{result.stderr[-3000:]}", file=sys.stderr)
        sys.exit(1)

    if os.path.exists(out):
        size_mb = os.path.getsize(out) / (1024 * 1024)
        final_dur = get_duration(out)
        print(f"\n=== Post-Processing Complete ===")
        print(f"  {out}")
        print(f"  {size_mb:.1f} MB, {final_dur:.1f}s")
    else:
        print("Error: output not created", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Post-process video: enhance voice, mix BGM, adjust speed"
    )
    parser.add_argument("input", help="Input video (composed video with voiceover)")
    parser.add_argument("--out", required=True, help="Output video path")
    parser.add_argument("--bgm", help="Background music file (MP3)")
    parser.add_argument("--bgm-volume", type=float, default=0.19,
                        help="BGM volume relative to voice (default: 0.19 = 19%%)")
    parser.add_argument("--speed", type=float, default=1.5,
                        help="Speed multiplier (default: 1.5)")
    parser.add_argument("--enhance", action="store_true",
                        help="Apply voice enhancement filters (auto-enabled when --bgm is used)")
    args = parser.parse_args()

    process_video(args)


if __name__ == "__main__":
    main()