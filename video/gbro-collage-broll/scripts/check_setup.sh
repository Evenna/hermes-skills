#!/usr/bin/env bash
# gbro-collage-broll environment self-check.
# Exit 0 = all good; exit 1 = at least one item missing (details on stdout).

set -u

FAIL=0

ok()   { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; FAIL=1; }

# 1. Mantai API key (env var or stored key file)
MANTA_KEY_FILE="$HOME/.workbuddy/skills/generate-multimodal-media/.manta_api_key"
if [ -n "${MANTA_API_KEY:-}" ]; then
  ok "MANTA_API_KEY 环境变量已设置"
elif [ -f "$MANTA_KEY_FILE" ] && [ -s "$MANTA_KEY_FILE" ]; then
  ok "Mantai API key 文件已就绪（generate-multimodal-media skill）"
else
  bad "Mantai API key 未设置（到 https://console.mantai.me/ 的「API Key」中复制，或设置 MANTA_API_KEY 环境变量）"
fi

# 2. ffmpeg / ffprobe
if command -v ffmpeg >/dev/null 2>&1 && command -v ffprobe >/dev/null 2>&1; then
  ok "ffmpeg / ffprobe 可用"
else
  bad "ffmpeg / ffprobe 缺失（macOS: brew install ffmpeg；Debian/Ubuntu: sudo apt install ffmpeg）"
fi

# 3. Python >= 3.10
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
  ok "python3 >= 3.10"
else
  bad "python3 缺失或版本低于 3.10"
fi

# 4. manta_media.py helper (for Gate 2 image generation)
MANTA_MEDIA="$HOME/.workbuddy/skills/generate-multimodal-media/scripts/manta_media.py"
if [ -f "$MANTA_MEDIA" ]; then
  ok "manta_media.py 可用（Gate 2 图片生成 + Gate 3 备用）"
else
  bad "manta_media.py 未找到（需要安装 generate-multimodal-media skill）"
fi

# 5. generate_seedance_video.py (Gate 3 video generation)
SEEDANCE_SCRIPT="$(dirname "$0")/generate_seedance_video.py"
if [ -f "$SEEDANCE_SCRIPT" ]; then
  ok "generate_seedance_video.py 可用（Gate 3 Seedance 视频生成）"
else
  bad "generate_seedance_video.py 未找到（应位于 scripts/ 目录）"
fi

exit $FAIL
