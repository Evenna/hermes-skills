#!/usr/bin/env python3
"""Render subtitle PNG overlays: square white bar, bold Heiti black text, auto wrap.

Features:
- Pure white square background (no rounded corners)
- Bold black Heiti (黑体) text, stroke-simulated boldness
- Auto line-wrapping with safe margins
- Sentence-ending punctuation (。，！？、) stripped
- Configurable position via margin_bottom

Usage:
    python3 burn_subtitles.py subtitles.srt output_dir/ [--font-size 52] [--margin-bottom 300]

Can also be imported: from burn_subtitles import render_subtitle, parse_srt
"""
import sys
import re
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PUNCTUATION_TO_STRIP = "。，？！、，；：""''（）【】《》"


def parse_srt(srt_path):
    """Parse SRT file into list of (start_ms, end_ms, text) tuples."""
    text = Path(srt_path).read_text(encoding="utf-8")
    blocks = text.strip().split("\n\n")
    entries = []
    for block in blocks:
        lines = block.strip().split("\n")
        if len(lines) < 3:
            continue
        ts_match = re.match(
            r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})",
            lines[1]
        )
        if not ts_match:
            continue
        h1, m1, s1, ms1 = map(int, ts_match.groups()[:4])
        h2, m2, s2, ms2 = map(int, ts_match.groups()[4:])
        start_ms = ((h1 * 60 + m1) * 60 + s1) * 1000 + ms1
        end_ms = ((h2 * 60 + m2) * 60 + s2) * 1000 + ms2
        subtitle_text = "\n".join(lines[2:]).strip()
        subtitle_text = subtitle_text.rstrip(PUNCTUATION_TO_STRIP)
        entries.append((start_ms, end_ms, subtitle_text))
    return entries


def wrap_text(text, font, max_width, draw):
    """Wrap Chinese text to fit within max_width pixels."""
    paragraphs = text.split("\n")
    wrapped_lines = []
    for para in paragraphs:
        if not para.strip():
            continue
        chars = list(para)
        current_line = ""
        for ch in chars:
            test_line = current_line + ch
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] > max_width:
                if current_line:
                    wrapped_lines.append(current_line)
                current_line = ch
            else:
                current_line = test_line
        if current_line:
            wrapped_lines.append(current_line)
    return wrapped_lines


def render_subtitle(text, width, height, font_size=52, margin_bottom=300, max_text_width_ratio=0.85):
    """Render subtitle with square white background bar and bold black Heiti text.

    Args:
        text: Subtitle text (punctuation already stripped)
        width: Video width (e.g., 1080)
        height: Video height (e.g., 1920)
        font_size: Font size in pt (default 52)
        margin_bottom: Pixels from bottom of frame to bottom of bar (default 300)
        max_text_width_ratio: Max text width as fraction of video width (default 0.85)

    Returns:
        PIL RGBA Image with transparent background and subtitle overlay
    """
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Load Heiti font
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

    max_text_width = int(width * max_text_width_ratio)
    lines = wrap_text(text, font, max_text_width, draw)
    if not lines:
        return img

    # Calculate line dimensions
    line_heights = []
    line_widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_heights.append(bbox[3] - bbox[1])
        line_widths.append(bbox[2] - bbox[0])

    line_spacing = int(font_size * 0.35)
    text_block_height = sum(line_heights) + line_spacing * (len(lines) - 1)

    # Bar dimensions with padding
    pad_x = 60
    pad_y = 40
    bar_width = max(line_widths) + pad_x * 2
    bar_height = text_block_height + pad_y * 2

    if bar_width > width - 40:
        bar_width = width - 40

    # Bar position: centered horizontally, at margin_bottom from bottom
    bar_left = (width - bar_width) // 2
    bar_top = height - margin_bottom - bar_height

    if bar_top < 20:
        bar_top = 20

    bar_bottom = bar_top + bar_height
    bar_right = bar_left + bar_width

    # Draw pure white square rectangle
    draw.rectangle(
        [bar_left, bar_top, bar_right, bar_bottom],
        fill=(255, 255, 255, 255),
    )

    # Draw bold black text
    text_y = bar_top + pad_y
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


def main():
    parser = argparse.ArgumentParser(description="Render subtitle PNG overlays")
    parser.add_argument("srt", help="Path to SRT file")
    parser.add_argument("out_dir", help="Output directory for PNGs")
    parser.add_argument("--font-size", type=int, default=52)
    parser.add_argument("--margin-bottom", type=int, default=300)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    entries = parse_srt(args.srt)
    W, H = 1080, 1920

    overlay_lines = []
    for i, (start_ms, end_ms, text) in enumerate(entries):
        png_path = out_dir / f"{i:03d}.png"
        img = render_subtitle(text, W, H, args.font_size, args.margin_bottom)
        img.save(png_path)

        start_sec = start_ms / 1000.0
        duration = (end_ms - start_ms) / 1000.0
        overlay_lines.append(
            f"[v{i}][sub{i}]overlay=0:0:enable='between(t,{start_sec:.3f},{start_sec+duration:.3f})'[v{i+1}]"
        )
        print(f"  [{i:02d}] {start_sec:.1f}-{start_sec+duration:.1f}s: {text[:50]}...")

    filter_path = out_dir / "overlay_filters.txt"
    filter_path.write_text("\n".join(overlay_lines))
    print(f"\nGenerated {len(entries)} subtitle PNGs")
    print(f"  font-size={args.font_size}px, margin-bottom={args.margin_bottom}px")


if __name__ == "__main__":
    main()
