#!/usr/bin/env bash
# 从一段视频里抽 7 秒 @25fps 的 JPG 序列 → seq/<key>/，并在最后打印帧数
# 用法： bash ext.sh <key> [秒]   （视频放 raw/<key>.mp4）
set -e
k=$1; LEN=${2:-7}
FF=${FFMPEG:-$(command -v ffmpeg || true)}
[ -z "$FF" ] && { echo "✗ 找不到 ffmpeg（apt install ffmpeg 或设 FFMPEG=/path）"; exit 1; }
[ -f "raw/$k.mp4" ] || { echo "✗ 缺 raw/$k.mp4"; exit 1; }
mkdir -p "seq/$k"
d=$($FF -i "raw/$k.mp4" 2>&1 | grep -o "Duration: [0-9:.]*" | cut -d' ' -f2 || true)
s=$(python3 -c "d='$d'; h,m,x=(d.split(':')+['0','0'])[:3] if d else ['0','0','0']; D=int(h)*3600+int(m)*60+float(x); print(max(0,min(1.0,D-$LEN)))")
$FF -loglevel error -y -ss "$s" -t "$LEN" -i "raw/$k.mp4" -vf "fps=25,scale=1440:-2,eq=contrast=1.04:saturation=0.92" -q:v 5 "seq/$k/%03d.jpg"
echo "$k $(ls seq/$k | wc -l) 帧（起点 ${s}s）"