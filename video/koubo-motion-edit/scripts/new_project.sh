#!/usr/bin/env bash
# 新建口播动画工程
# 用法： bash scripts/new_project.sh <工程目录> [horiz|vert]
#   horiz = 1920×1080 横屏（模板来自 v4 FDE 引擎）
#   vert  = 1080×1920 竖屏（模板来自 v6 引擎，默认）
set -e
S=$(cd "$(dirname "$0")/.." && pwd)
D=$1; O=${2:-vert}
[ -z "$D" ] && { echo "用法: new_project.sh <工程目录> [horiz|vert]"; exit 1; }
[ -d "$S/templates/$O" ] || { echo "✗ 没有 templates/$O"; exit 1; }
mkdir -p "$D"/{seq,raw,talk,audio/raw,stills,strips}
cp "$S/templates/$O/"* "$D/"
cp -r "$S/templates/fx" "$D/"
cp -r "$S/templates/fonts" "$D/"                      # Anton / Bebas / JBM，410KB
cp "$S/scripts/"{mix.py,page.py,publish.py,render_mp4.sh,strips.js,fetch.py,dl.py,ext.sh,export_sync.js,chrome.js} "$D/"
cp "$S/templates/HANDOFF.md" "$D/HANDOFF.md"
cp "$S/assets/audio/"*.mp3 "$D/audio/raw/" 2>/dev/null || true
# puppeteer 装在 skill 目录，工程里链过去即可
if [ -d "$S/node_modules" ]; then ln -sfn "$S/node_modules" "$D/node_modules"; else echo "⚠ 还没装依赖：先跑 bash $S/scripts/setup.sh"; fi
[ -f "$S/.chrome-path" ] && cp "$S/.chrome-path" "$D/"
[ -f "$D/frames.js" ] || echo 'window.SEQ={};' > "$D/frames.js"
[ -f "$D/shots.js" ] || cp "$S/templates/demo-shots.js" "$D/shots.js"
[ -f "$D/koubo.config.json" ] || cat > "$D/koubo.config.json" <<JSON
{
  "title": "$(basename "$D")",
  "slug": "$(basename "$D")",
  "mp4": "$(basename "$D").mp4",
  "width": $([ "$O" = horiz ] && echo 1920 || echo 1080),
  "height": $([ "$O" = horiz ] && echo 1080 || echo 1920),
  "bgm": "m623",
  "repo": "",
  "branch": "main",
  "sitePath": "$(basename "$D")"
}
JSON
if [ "$O" = horiz ]; then
  sed -i 's/width: 1080, height: 1920/width: 1920, height: 1080/g' "$D/strips.js" "$D/mix.py" 2>/dev/null || true
fi
echo "✓ 工程已建：$D（$O）"
echo "  下一步：照分镜写 shots.js（现在里面是 3 镜演示）→ node qa.js → node render.js stills"