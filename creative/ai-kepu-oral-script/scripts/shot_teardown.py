#!/usr/bin/env python3
"""拆一条参考视频的画面层：镜头切点 / 镜长分布 / 真人占比 / 屏幕文字覆盖率。

用法:
    python3 shot_teardown.py IN.mp4 -o OUTDIR [--scene-thr 0.3] [--face] [--ocr]
                            [--chapters 0,45,60,155]   # 章节点(秒)，可选

依赖: ffmpeg / ffprobe 必须有；--face 需要 opencv-python-headless==4.10.*（5.x 已删 CascadeClassifier）；
      --ocr 需要 tesseract（`tesseract in.jpg stdout tsv`）。

输出: OUTDIR/frames/*.jpg（每镜一帧）、OUTDIR/shots.csv、终端汇总。

注意: 这套流程是 2026-11-26 那次会话的打法重写版，重写后未在本机复跑过；第一次用在
      新视频上时先用前 30 秒核对 shots.csv 的切点是否合理，再信后面的统计。
"""
import argparse
import csv
import json
import os
import re
import shutil
import statistics
import subprocess
import sys

PTS_RE = re.compile(r"pts_time:\s*([0-9.]+)")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", path])
    try:
        return float(r.stdout.strip())
    except ValueError:
        sys.exit(f"ffprobe 拿不到时长: {r.stderr[:300]}")


def probe_size(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,r_frame_rate",
             "-of", "json", path])
    try:
        s = json.loads(r.stdout)["streams"][0]
        return int(s["width"]), int(s["height"])
    except Exception:
        return 1920, 1080


def scene_cuts(path, thr):
    """返回切点秒列表。scene 检测打的是 pts 时间，不是帧号。"""
    r = run(["ffmpeg", "-nostats", "-hide_banner", "-i", path,
             "-filter_complex", f"select='gt(scene,{thr})',showinfo",
             "-an", "-f", "null", "-"])
    times = sorted({float(m) for m in PTS_RE.findall(r.stderr)})
    return [t for t in times if t > 0.05]


def build_shots(cuts, duration):
    edges = [0.0] + cuts + [duration]
    edges = sorted(set(edges))
    shots, i = [], 1
    for a, b in zip(edges, edges[1:]):
        if b - a < 0.04:
            continue
        shots.append({"idx": i, "start": round(a, 3), "end": round(b, 3),
                      "dur": round(b - a, 3)})
        i += 1
    return shots


def grab_frame(path, t, dst, height=720):
    run(["ffmpeg", "-nostats", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", path,
         "-frames:v", "1", "-vf", f"scale=-2:{height}", "-q:v", "4", "-y", dst])


def pct(vals, p):
    if not vals:
        return 0.0
    vals = sorted(vals)
    k = min(len(vals) - 1, max(0, int(round((len(vals) - 1) * p))))
    return vals[k]


def face_hit(img_path, cascade):
    import cv2
    img = cv2.imread(img_path)
    if img is None:
        return False
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5,
                                     minSize=(48, 48))
    return len(faces) > 0


def ocr_stats(img_path):
    """返回 (文字框数, 中位框高px)。tesseract 不在就返回 None。"""
    r = run(["tesseract", img_path, "stdout", "tsv"])
    if r.returncode != 0:
        return None
    n, heights = 0, []
    for line in r.stdout.splitlines()[1:]:
        cols = line.split("\t")
        if len(cols) < 12:
            continue
        txt, h = cols[11].strip(), cols[9]
        if not txt or not h.isdigit() or int(h) == 0:
            continue
        n += 1
        heights.append(int(h))
    return n, (statistics.median(heights) if heights else 0)


def summarize(shots, duration, frame_dir, do_face, do_ocr, height):
    durs = [s["dur"] for s in shots]
    total = sum(durs) or 1
    out = {
        "duration_s": round(duration, 1),
        "shots": len(shots),
        "mean_s": round(total / len(durs), 2),
        "median_s": round(statistics.median(durs), 2),
        "p90_s": round(pct(durs, 0.9), 2),
        "max_s": round(max(durs), 2),
        "cuts_per_min": round(len(durs) / (total / 60), 1),
        "share_under_1s": f"{sum(1 for d in durs if d < 1) / len(durs):.0%}",
        "share_under_2s": f"{sum(1 for d in durs if d < 2) / len(durs):.0%}",
        "longest5": [(s["idx"], s["start"], s["dur"]) for s in
                     sorted(shots, key=lambda s: -s["dur"])[:5]],
    }
    if do_face:
        import cv2
        cas = cv2.CascadeClassifier(cv2.data.haarcascades +
                                    "haarcascade_frontalface_default.xml")
        if cas.empty():
            out["face_share"] = "级联文件加载失败，跳过"
        else:
            hits = sum(1 for s in shots if face_hit(s["_frame"], cas))
            out["face_share"] = f"{hits / len(shots):.0%}（{hits}/{len(shots)} 镜有正脸）"
    if do_ocr:
        res = [ocr_stats(s["_frame"]) for s in shots]
        res = [x for x in res if x]
        if not res:
            out["text"] = "tesseract 不可用"
        else:
            with_txt = sum(1 for n, _ in res if n > 0)
            hs = [h for n, h in res if n > 0 and h]
            k = height / 720.0
            out["shot_with_text"] = f"{with_txt / len(res):.0%}"
            if hs:
                out["median_text_h_px@720p"] = round(statistics.median(hs), 1)
                out["median_text_h_px@1080p"] = round(statistics.median(hs) * k, 1)
    return out


def chapter_stats(shots, marks):
    if not marks:
        return None
    marks = sorted(marks)
    res, prev = [], 0.0
    for m in marks + [shots[-1]["end"]]:
        seg = [s for s in shots if prev <= s["start"] < m]
        if seg:
            d = sum(s["dur"] for s in seg)
            res.append({"from": round(prev, 1), "to": round(m, 1),
                        "shots": len(seg),
                        "cuts_per_min": round(len(seg) / (d / 60), 1)})
        prev = m
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("-o", "--outdir", default="./teardown")
    ap.add_argument("--scene-thr", type=float, default=0.3)
    ap.add_argument("--face", action="store_true")
    ap.add_argument("--ocr", action="store_true")
    ap.add_argument("--chapters", default="", help="逗号分隔的章节点(秒)")
    ap.add_argument("--frame-height", type=int, default=720)
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("没有 ffmpeg")

    dur = probe_duration(a.video)
    w, h = probe_size(a.video)
    frame_dir = os.path.join(a.outdir, "frames")
    os.makedirs(frame_dir, exist_ok=True)

    cuts = scene_cuts(a.video, a.scene_thr)
    shots = build_shots(cuts, dur)
    for s in shots:
        dst = os.path.join(frame_dir, f"{s['idx']:04d}.jpg")
        grab_frame(a.video, s["start"] + min(0.5, s["dur"] / 2), dst, a.frame_height)
        s["_frame"] = dst

    with open(os.path.join(a.outdir, "shots.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["idx", "start_s", "end_s", "dur_s"])
        for s in shots:
            wr.writerow([s["idx"], s["start"], s["end"], s["dur"]])

    summary = summarize(shots, dur, frame_dir, a.face, a.ocr, a.frame_height)
    summary["source"] = {"path": a.video, "size": f"{w}x{h}", "scene_thr": a.scene_thr}
    marks = [float(x) for x in a.chapters.split(",") if x.strip()]
    ch = chapter_stats(shots, marks)
    if ch:
        summary["chapters"] = ch

    with open(os.path.join(a.outdir, "summary.json"), "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"\n帧: {frame_dir}  shots.csv: {a.outdir}/shots.csv")


if __name__ == "__main__":
    main()
