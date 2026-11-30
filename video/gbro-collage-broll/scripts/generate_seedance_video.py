#!/usr/bin/env python3
"""
Generates collage B-roll videos using Mantai Seedance (doubao-seedance-2.0-fast).
Replaces the original Gemini Omni Flash generate_video.py.

Reads the same batch JSON format (omni-jobs.json) for backward compatibility.
Each job submits a Seedance image-to-video task via the Mantai API,
polls until completion, downloads the video, and strips audio with ffmpeg.
"""

import argparse
import base64
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE_URL = "https://llm.mantai.me/v1"

# Resolve Mantai API key from multiple skill locations
_MANTA_KEY_CANDIDATES = [
    Path.home() / ".workbuddy" / "skills" / "generate-multimodal-media" / ".manta_api_key",
]


def get_api_key():
    """Retrieves Mantai API key from env or stored key file."""
    value = os.environ.get("MANTA_API_KEY")
    if value:
        return value.strip()
    for candidate in _MANTA_KEY_CANDIDATES:
        if candidate.exists():
            value = candidate.read_text(encoding="utf-8").strip()
            if value:
                return value
    raise SystemExit(
        "Missing MANTA_API_KEY. Set the MANTA_API_KEY environment variable, "
        "or ensure the key file exists at "
        "~/.workbuddy/skills/generate-multimodal-media/.manta_api_key"
    )


def request_json(method, path, payload=None, timeout=120):
    """Makes an authenticated JSON request to the Mantai API."""
    api_key = get_api_key()
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL + path,
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc


def encode_image_data_url(path):
    """Encodes a local image file as a data URL for the API."""
    path_obj = Path(path)
    if not path_obj.exists():
        raise FileNotFoundError(f"Image not found: {path}")
    mime = mimetypes.guess_type(path_obj.name)[0] or "image/png"
    encoded = base64.b64encode(path_obj.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def submit_video_task(prompt, images, seconds=5, ratio="9:16", resolution="1080p"):
    """Submits a Seedance image-to-video task and returns the task ID."""
    payload = {
        "model": "doubao-seedance-2.0-fast",
        "prompt": prompt,
        "seconds": str(seconds),
        "metadata": {
            "resolution": resolution,
            "ratio": ratio,
            "camera_fixed": True,
            "watermark": False,
        },
    }
    if images:
        payload["images"] = images
    response = request_json("POST", "/videos", payload, timeout=120)
    task_id = response.get("id") or response.get("task_id")
    if not task_id:
        raise RuntimeError(f"No task ID in response: {response}")
    print(f"  Task submitted: {task_id}")
    return task_id


def poll_task(task_id, interval=10, max_wait=300):
    """Polls a video task until completed or failed."""
    deadline = time.time() + max_wait
    while time.time() <= deadline:
        result = request_json("GET", f"/videos/{task_id}")
        status = result.get("status", "unknown")
        progress = result.get("progress")
        url = (result.get("metadata") or {}).get("url", "")
        progress_str = f" ({progress}%)" if progress is not None else ""
        print(f"  [{task_id}] status={status}{progress_str}")
        if status == "failed":
            error_msg = (result.get("error") or {}).get("message", "Unknown error")
            raise RuntimeError(f"Video task failed: {error_msg}")
        if status == "completed" and url:
            return url
        time.sleep(interval)
    raise RuntimeError(f"Timed out waiting for task {task_id}")


def download_video(url, output_path):
    """Downloads a video from a URL to a local file."""
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "gbro-collage-broll/1.0"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        out_path.write_bytes(resp.read())
    print(f"  Downloaded: {out_path}")
    return out_path


def strip_audio(input_path, output_path):
    """Strips the audio track from a video using ffmpeg."""
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(input_path), "-map", "0:v:0", "-c:v", "copy", "-an", str(output_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        print(f"  Audio stripped: {output_path}")
        return Path(output_path)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"  Warning: ffmpeg audio strip failed, keeping original: {input_path}", file=sys.stderr)
        return Path(input_path)


def run_job(job):
    """Runs a single Seedance video generation job."""
    prompt = job.get("prompt")
    if not prompt:
        return {"job": job, "status": "SKIPPED", "error": "Empty prompt"}

    image_paths = job.get("image", [])
    if isinstance(image_paths, str):
        image_paths = [image_paths]

    output_path = job.get("output", "output.mp4")
    aspect_ratio = job.get("aspect_ratio", "9:16")
    duration = job.get("duration", 5)
    resolution = job.get("resolution", "1080p")

    # Map aspect ratio to Seedance ratio format
    ratio_map = {"9:16": "9:16", "16:9": "16:9", "1:1": "1:1"}
    ratio = ratio_map.get(aspect_ratio, "9:16")

    print(f"\n[Job] Prompt: {prompt[:80]}...")
    print(f"  Images: {len(image_paths)} | Duration: {duration}s | Ratio: {ratio}")

    try:
        # Encode local images as data URLs
        encoded_images = []
        for img_path in image_paths:
            if img_path.startswith(("http://", "https://", "data:")):
                encoded_images.append(img_path)
            else:
                print(f"  Encoding image: {img_path}")
                encoded_images.append(encode_image_data_url(img_path))

        # Submit task
        task_id = submit_video_task(
            prompt=prompt,
            images=encoded_images,
            seconds=duration,
            ratio=ratio,
            resolution=resolution,
        )

        # Poll until complete
        video_url = poll_task(task_id)

        # Download
        download_video(video_url, output_path)

        # Strip audio (collage B-roll is silent)
        noaudio_path = str(output_path).replace(".mp4", "-noaudio.mp4")
        final_path = strip_audio(output_path, noaudio_path)

        return {"job": job, "status": "SUCCESS", "output_path": str(final_path), "task_id": task_id}
    except Exception as e:
        print(f"  [FAILED] {e}", file=sys.stderr)
        return {"job": job, "status": "FAILED", "error": str(e)}


def main():
    parser = argparse.ArgumentParser(
        description="Generate collage B-roll videos using Mantai Seedance (doubao-seedance-2.0-fast)."
    )
    parser.add_argument("--batch", required=True, help="Path to JSON file containing an array of generation jobs")
    parser.add_argument("--concurrency", type=int, default=2, help="Max concurrent tasks (default: 2)")
    args = parser.parse_args()

    if not os.path.exists(args.batch):
        print(f"Error: Batch file '{args.batch}' not found.", file=sys.stderr)
        sys.exit(1)

    with open(args.batch, "r", encoding="utf-8") as f:
        jobs = json.load(f)

    if not isinstance(jobs, list):
        print("Error: Batch JSON must contain a list of job objects.", file=sys.stderr)
        sys.exit(1)

    print(f"Loaded {len(jobs)} jobs. Running with concurrency={args.concurrency}...")
    print(f"Model: doubao-seedance-2.0-fast (cheapest Seedance)\n")

    results = []
    with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
        futures = {executor.submit(run_job, job): job for job in jobs}
        for future in as_completed(futures):
            results.append(future.result())

    # Summary
    print("\n" + "=" * 50)
    print("BATCH EXECUTION SUMMARY")
    print("=" * 50)
    success = sum(1 for r in results if r["status"] == "SUCCESS")
    failed = sum(1 for r in results if r["status"] == "FAILED")
    skipped = sum(1 for r in results if r["status"] == "SKIPPED")
    print(f"Total: {len(results)} | Success: {success} | Failed: {failed} | Skipped: {skipped}\n")
    for r in results:
        prompt = r["job"].get("prompt", "")[:60]
        if r["status"] == "SUCCESS":
            print(f"  [SUCCESS] {prompt}... -> {r['output_path']}")
        else:
            print(f"  [{r['status']}] {prompt}... -> {r.get('error', '')}")
    print("=" * 50)

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
