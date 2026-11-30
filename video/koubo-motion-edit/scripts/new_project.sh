#!/usr/bin/env bash
# 新建口播动画工程： bash new_project.sh <目录> horiz|vert
set -e
D=$1; O=${2:-horiz}; S=$(cd "$(dirname "$0")/.." && pwd)
[ -z "$D" ] && { echo "用法: new_project.sh <dir> horiz|vert"; exit 1; }
mkdir -p "$D"/{seq,talk,audio/raw,stills,strips}
cp "$S/templates/$O/"* "$D/"; cp -r "$S/templates/fx" "$D/"
cp "$S/scripts/"{mix.py,strips.js,fetch.py,dl.py,ext.sh,export_sync.js} "$D/"
cp "$S/templates/HANDOFF.md" "$D/HANDOFF.md"
if [ -d /root/anim/v6/fonts ]; then cp -rL /root/anim/v6/fonts "$D/"; else echo "⚠ 缺字体：放 Anton/Bebas/JBM 到 $D/fonts"; fi
[ -f "$D/frames.js" ] || echo 'window.SEQ={};' > "$D/frames.js"
if [ "$O" = horiz ]; then sed -i 's/width: 1080, height: 1920/width: 1920, height: 1080/g' "$D/strips.js" "$D/mix.py" 2>/dev/null || true; fi
echo "工程已建：$D（$O）。下一步：照分镜写 shots*.js 并在 stage.html 引入。"
