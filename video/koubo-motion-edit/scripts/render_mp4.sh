#!/usr/bin/env bash
# 合成成片：frames/*.jpg + audio/mix.wav → <slug>.mp4
# 用法： bash render_mp4.sh [输出文件]     （默认读 koubo.config.json 的 mp4）
# 需要一个带 libx264 的 ffmpeg；系统 ffmpeg 没有就自动用 pip 的 imageio-ffmpeg。
set -e
OUT=${1:-$(python3 -c "import json;print(json.load(open('koubo.config.json')).get('mp4','out.mp4'))" 2>/dev/null || echo out.mp4)}
BR=$(python3 -c "import json;print(json.load(open('koubo.config.json')).get('videoBitrate','20M'))" 2>/dev/null || echo 20M)

pick_ffmpeg() {
  for c in "${FFMPEG:-}" "$(command -v ffmpeg || true)" "$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())' 2>/dev/null || true)"; do
    [ -n "$c" ] && [ -x "$c" ] && "$c" -hide_banner -encoders 2>/dev/null | grep -q libx264 && { echo "$c"; return 0; }
  done
  return 1
}
FF=$(pick_ffmpeg) || {
  echo "✗ 没有带 libx264 的 ffmpeg。任选一个："
  echo "   pip install imageio-ffmpeg     ← 最省事，自带完整 ffmpeg"
  echo "   apt install ffmpeg / brew install ffmpeg"
  exit 1
}
[ -d frames ] || { echo "✗ 没有 frames/：先 node render.js frames 0 4"; exit 1; }
[ -f audio/mix.wav ] || { echo "✗ 没有 audio/mix.wav：先 python3 mix.py"; exit 1; }

"$FF" -v error -y -framerate 25 -i frames/%05d.jpg -i audio/mix.wav \
  -c:v libx264 -b:v "$BR" -maxrate "$BR" -bufsize 40M -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 320k -ar 48000 -shortest "$OUT"
S=$(du -m "$OUT" | cut -f1)
echo "✓ $OUT  ${S}MB  $(python3 -c "import json;print(json.load(open('shots.json'))[-1]['t0']+json.load(open('shots.json'))[-1]['dur'])" 2>/dev/null || echo '')s"
[ "$S" -gt 50 ] && echo "⚠ 超过 50MB：把 koubo.config.json 的 videoBitrate 降到 12M 重跑"
echo "ffmpeg used: $FF"