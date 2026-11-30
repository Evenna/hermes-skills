#!/usr/bin/env python3
"""Post a video to Xiaohongshu using the xhs_cli library.

The xhs CLI only supports `--images` for image posts. This script uses the
underlying xhs_cli library directly to upload and publish video notes.

Requirements:
  - xiaohongshu-cli installed (uv tool install xiaohongshu-cli)
  - Authenticated (xhs login)

Usage:
  xhs python3 scripts/post_video.py \
    --video final.mp4 \
    --cover cover.jpg \
    --title "标题" \
    --body "正文内容" \
    --topics "AI,科技"

  # Auto-extract cover from video first frame
  xhs python3 scripts/post_video.py \
    --video final.mp4 \
    --auto-cover \
    --title "标题" \
    --body "正文内容"
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile


def find_xhs_python():
    """Find the Python interpreter with xhs_cli installed."""
    candidates = [
        f"{os.path.expanduser('~')}/.local/share/uv/tools/xiaohongshu-cli/bin/python",
        f"{os.path.expanduser('~')}/.local/bin/xhs",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return sys.executable


def find_xhs_site():
    """Find xhs_cli site-packages directory."""
    candidates = []
    for pattern in [
        f"{os.path.expanduser('~')}/.local/share/uv/tools/xiaohongshu-cli/lib/python*/site-packages",
        f"{os.path.expanduser('~')}/.local/pipx/venvs/xiaohongshu-cli/lib/python*/site-packages",
    ]:
        import glob
        candidates.extend(glob.glob(pattern))
    for c in candidates:
        if os.path.isdir(c):
            return c
    return None


def extract_cover(video_path, out_path):
    """Extract first frame as cover image."""
    subprocess.run([
        "ffmpeg", "-y", "-i", video_path,
        "-vframes", "1", "-q:v", "2", out_path,
    ], check=True, capture_output=True)
    print(f"Cover extracted: {out_path}")


def post_video(args):
    """Upload and publish video note."""
    xhs_site = find_xhs_site()
    if not xhs_site:
        print("Error: xiaohongshu-cli not found. Install with: uv tool install xiaohongshu-cli", file=sys.stderr)
        sys.exit(1)

    sys.path.insert(0, xhs_site)

    from xhs_cli.client import XhsClient
    from xhs_cli.cookies import load_saved_cookies

    # Load cookies
    cookies = load_saved_cookies()
    if not cookies:
        print("Error: No cookies found. Run 'xhs login' first.", file=sys.stderr)
        sys.exit(1)
    print(f"Cookies loaded: {len(cookies)} cookies")

    # Handle cover
    cover_path = args.cover
    if args.auto_cover and not cover_path:
        cover_path = os.path.join(tempfile.gettempdir(), "xhs_video_cover.jpg")
        extract_cover(args.video, cover_path)

    if not cover_path or not os.path.exists(cover_path):
        print("Error: cover image required (--cover or --auto-cover)", file=sys.stderr)
        sys.exit(1)

    client = XhsClient(cookies, timeout=120.0, request_delay=1.5)

    try:
        # Step 1: Upload cover
        print("\n[1/3] Uploading cover image...")
        cover_permit = client.get_upload_permit(file_type="image")
        cover_file_id = cover_permit["fileId"]
        cover_token = cover_permit["token"]
        client.upload_file(cover_file_id, cover_token, cover_path)
        print(f"  Cover uploaded: {cover_file_id}")

        # Step 2: Upload video
        print("\n[2/3] Uploading video...")
        video_size = os.path.getsize(args.video)
        print(f"  Video size: {video_size / 1024 / 1024:.1f} MB")
        video_permit = client.get_upload_permit(file_type="video")
        video_file_id = video_permit["fileId"]
        video_token = video_permit["token"]
        client.upload_file(video_file_id, video_token, args.video, content_type="video/mp4")
        print(f"  Video uploaded: {video_file_id}")

        # Step 3: Create note
        print("\n[3/3] Creating video note...")

        # Build topics
        topics = []
        if args.topics:
            for t in args.topics.split(","):
                t = t.strip()
                if t:
                    topics.append({"name": t, "id": t})

        data = {
            "common": {
                "type": "video",
                "title": args.title,
                "note_id": "",
                "desc": args.body,
                "source": '{"type":"web","ids":"","extraInfo":"{\\"subType\\":\\"official\\"}"}',
                "business_binds": '{"version":1,"noteId":0,"noteOrderBind":{},"notePostTiming":{"postTime":null},"noteCollectionBind":{"id":""}}',
                "ats": [],
                "hash_tag": [],
                "post_loc": {},
                "privacy_info": {"op_type": 1, "type": 0},
            },
            "image_info": None,
            "video_info": {
                "file_id": video_file_id,
                "cover": {"file_id": cover_file_id},
                "media": {
                    "file_id": video_file_id,
                    "video_cover_file_id": cover_file_id,
                },
            },
        }

        if topics:
            data["common"]["topics"] = topics

        result = client._main_api_post("/web_api/sns/v2/note", data, {
            "origin": "https://creator.xiaohongshu.com",
            "referer": "https://creator.xiaohongshu.com/",
        })

        note_id = result.get("id", "unknown")
        print(f"\n  SUCCESS! Note published!")
        print(f"  Note ID: {note_id}")
        print(f"  URL: https://www.xiaohongshu.com/explore/{note_id}")

    except Exception as e:
        print(f"\n  ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        client.close()


def main():
    parser = argparse.ArgumentParser(description="Post a video to Xiaohongshu")
    parser.add_argument("--video", required=True, help="Video file path (MP4)")
    parser.add_argument("--cover", help="Cover image path (JPG/PNG)")
    parser.add_argument("--auto-cover", action="store_true", help="Extract cover from video first frame")
    parser.add_argument("--title", required=True, help="Note title")
    parser.add_argument("--body", required=True, help="Note body text")
    parser.add_argument("--topics", help="Comma-separated topics (e.g. 'AI,科技')")
    args = parser.parse_args()

    post_video(args)


if __name__ == "__main__":
    main()