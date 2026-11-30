#!/usr/bin/env python3
"""Convert diagram/schematic PNG images to static video clips.

Use this instead of image-to-video (i2v) for diagrams, architecture diagrams,
or any image where full content visibility is critical. i2v tools like Seedance
may crop or resize images, losing important content.

Usage:
    # Convert a single image
    python3 make_static_diagrams.py diagram.png --out diagram-static.mp4 --duration 10

    # Batch convert all PNGs in a directory
    python3 make_static_diagrams.py --batch images/ --out-dir broll/ --duration 10 --width 1080 --height 1920
"""
import argparse
import subprocess
import sys
from pathlib import Path


def make_static_video(image_path, out_path, duration=10, width=1080, height=1920, fps=30):
    """Convert a static image to a video clip with proper scaling and padding.

    The image is scaled to fit within the target resolution (letterbox, no cropping)
    and padded with black bars. The video duration is set by the --duration parameter.

    Args:
        image_path: Path to source PNG/JPG image
        out_path: Output MP4 path
        duration: Video duration in seconds
        width: Target video width
        height: Target video height
        fps: Frame rate
    """
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", str(image_path),
        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
               f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black",
        "-c:v", "libx264",
        "-t", str(duration),
        "-pix_fmt", "yuv420p",
        "-r", str(fps),
        str(out_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error converting {image_path}:\n{result.stderr[-1000:]}", file=sys.stderr)
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description="Convert diagram images to static video clips")
    parser.add_argument("image", nargs="?", help="Single image to convert")
    parser.add_argument("--out", help="Output path for single image")
    parser.add_argument("--batch", help="Directory of images to batch convert")
    parser.add_argument("--out-dir", help="Output directory for batch mode")
    parser.add_argument("--duration", type=float, default=10, help="Video duration in seconds")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    if args.batch:
        # Batch mode
        in_dir = Path(args.batch)
        out_dir = Path(args.out_dir) if args.out_dir else in_dir.parent / "broll-static"
        out_dir.mkdir(parents=True, exist_ok=True)

        images = sorted(list(in_dir.glob("*.png")) + list(in_dir.glob("*.jpg")))
        if not images:
            print(f"No images found in {in_dir}", file=sys.stderr)
            sys.exit(1)

        print(f"Converting {len(images)} images to static video clips...")
        success = 0
        for img in images:
            out_path = out_dir / f"{img.stem}-static.mp4"
            if make_static_video(img, out_path, args.duration, args.width, args.height, args.fps):
                print(f"  {img.name} -> {out_path.name}")
                success += 1
            else:
                print(f"  FAILED: {img.name}", file=sys.stderr)

        print(f"\nDone: {success}/{len(images)} converted")

    elif args.image and args.out:
        # Single image mode
        if make_static_video(args.image, args.out, args.duration, args.width, args.height, args.fps):
            print(f"Created: {args.out}")
        else:
            sys.exit(1)

    else:
        print("Error: provide either (image + out) or (--batch + --out-dir)", file=sys.stderr)
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
