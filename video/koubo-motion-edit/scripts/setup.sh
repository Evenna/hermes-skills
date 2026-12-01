#!/usr/bin/env bash
# 一次性装好本 skill 的依赖：node 依赖（puppeteer 自带 Chrome）+ python 依赖 + ffmpeg 检查
# 用法： bash scripts/setup.sh
set -e
S=$(cd "$(dirname "$0")/.." && pwd)
cd "$S"
command -v node >/dev/null || { echo "✗ 缺 node（需 ≥18）。装完再来。"; exit 1; }
echo "→ npm i puppeteer（首次会下载 Chrome，约 150MB）"
npm i --no-audit --no-fund --loglevel=error puppeteer@25 2>/dev/null || npm i --no-audit --no-fund puppeteer
echo "→ 确保 Chrome 就位"
CHROME=$(node -e "const p=require('puppeteer');Promise.resolve(p.executablePath()).then(x=>console.log(x)).catch(()=>{})" 2>/dev/null | tail -1)
if [ -z "$CHROME" ] || [ ! -f "$CHROME" ]; then
  CHROME=$(npx --yes puppeteer browsers install chrome 2>/dev/null | tail -1 | awk '{print $2}')
fi
if [ -n "$CHROME" ] && [ -f "$CHROME" ]; then
  printf '%s' "$CHROME" > "$S/.chrome-path"
  echo "✓ Chrome: $CHROME（已记进 .chrome-path）"
else
  echo "⚠ 没装上 Chrome（网络被挡？）。装系统的 chromium，或设 CHROME_PATH=/path/to/chrome 再跑。"
fi
node -e "console.log('✓ puppeteer', require('puppeteer/package.json').version)"
python3 -c "import numpy, PIL" 2>/dev/null && echo "✓ python numpy + Pillow" || {
  echo "→ pip install numpy pillow"; python3 -m pip install -q numpy pillow || pip3 install -q numpy pillow; }
if command -v ffmpeg >/dev/null; then echo "✓ ffmpeg $(ffmpeg -version | head -1 | cut -d' ' -f1-3)"; else
  echo "⚠ 缺 ffmpeg：apt install ffmpeg / brew install ffmpeg，或设 FFMPEG=/path/to/ffmpeg"; fi
echo "✓ 依赖就绪。建工程： bash scripts/new_project.sh ~/anim/my-film vert"