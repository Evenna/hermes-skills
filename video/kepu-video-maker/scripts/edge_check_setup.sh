#!/bin/bash
# Environment self-check for kepu-video-maker edge-tts variant
# Checks: Python, edge-tts, ffmpeg/ffprobe, gbro-collage-broll skill, Mantai API key

set -e

PYTHON="/Users/evennazhang/.workbuddy/binaries/python/envs/default/bin/python3"
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
GBRO_DIR="$HOME/.workbuddy/skills/gbro-collage-broll"
MM_DIR="$HOME/.workbuddy/skills/generate-multimodal-media"

echo "=== kepu-video-maker (edge-tts variant) Environment Check ==="

# 1. Python
if command -v "$PYTHON" &>/dev/null || [ -x "$PYTHON" ]; then
    PY_VER=$("$PYTHON" --version 2>&1)
    echo "[OK] Python: $PY_VER"
else
    echo "[FAIL] Python not found at $PYTHON"
    echo "  Fix: Ensure managed Python is installed"
    exit 1
fi

# 2. edge-tts
if "$PYTHON" -c "import edge_tts" 2>/dev/null; then
    echo "[OK] edge-tts installed"
else
    echo "[FAIL] edge-tts not installed"
    echo "  Fix: $PYTHON -m pip install edge-tts"
    exit 1
fi

# 3. ffmpeg
if command -v ffmpeg &>/dev/null; then
    FF_VER=$(ffmpeg -version 2>&1 | head -1)
    echo "[OK] ffmpeg: $FF_VER"
else
    echo "[FAIL] ffmpeg not found"
    echo "  Fix: brew install ffmpeg"
    exit 1
fi

# 4. ffprobe
if command -v ffprobe &>/dev/null; then
    echo "[OK] ffprobe available"
else
    echo "[FAIL] ffprobe not found"
    echo "  Fix: brew install ffmpeg (includes ffprobe)"
    exit 1
fi

# 5. gbro-collage-broll skill
if [ -d "$GBRO_DIR" ]; then
    echo "[OK] gbro-collage-broll skill found"
else
    echo "[WARN] gbro-collage-broll skill not found at $GBRO_DIR"
    echo "  B-roll generation will not work without it."
    echo "  Install from: https://github.com/pyang5166/gbro-collage-broll"
fi

# 6. generate-multimodal-media skill (for Mantai API)
if [ -d "$MM_DIR" ]; then
    echo "[OK] generate-multimodal-media skill found"
else
    echo "[WARN] generate-multimodal-media skill not found at $MM_DIR"
    echo "  Needed for Mantai gpt-image-2 (Gate 2 of gbro) and Seedance video generation."
fi

# 7. Mantai API key
if [ -f "$MM_DIR/.manta_api_key" ] || [ -n "$MANTA_API_KEY" ]; then
    echo "[OK] Mantai API key configured"
else
    echo "[FAIL] Mantai API key not found"
    echo "  Fix: Set MANTA_API_KEY env var or create $MM_DIR/.manta_api_key"
    exit 1
fi

# 8. tts_generate.py
if [ -f "$SKILL_DIR/scripts/tts_generate.py" ]; then
    echo "[OK] tts_generate.py found"
else
    echo "[FAIL] tts_generate.py missing"
    exit 1
fi

# 9. compose_video.py
if [ -f "$SKILL_DIR/scripts/compose_video.py" ]; then
    echo "[OK] compose_video.py found"
else
    echo "[FAIL] compose_video.py missing"
    exit 1
fi

echo ""
echo "All checks passed. Ready to compose videos!"
