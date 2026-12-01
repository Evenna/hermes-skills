#!/usr/bin/env python3
"""mix.py — BGM 按分镜段落自动化 + SFX 按 c.sfx 打点混音 → audio/mix.wav + audio/cue.tsv

用法（在工程根目录）： python3 mix.py
依赖：ffmpeg 在 PATH（或设 FFMPEG=/path/to/ffmpeg）、numpy。

BGM 自动化优先级：
1. 工程里有 audio/bgm.tsv → 按它来（每行：起秒\t止秒\t电平，电平写 stop 表示全停，或 -22 这类 dB）
2. 否则按镜自动：TALK -24 / FULL -20 / 其他 -22；镜定义里写了 bgm:'off'|'low'|'high' 的优先。
BGM 文件默认 audio/raw/m623.mp3，可用 koubo.config.json 的 bgm 字段或环境变量 BGM 换。
"""
import json, os, shutil, subprocess, sys
import numpy as np

SR = 48000


def find_ffmpeg():
    for c in (os.environ.get("FFMPEG"), shutil.which("ffmpeg"), "/usr/bin/ffmpeg", "/usr/local/bin/ffmpeg"):
        if c and (os.path.isfile(c) or shutil.which(c)):
            return c
    sys.exit("✗ 找不到 ffmpeg。装一个（apt install ffmpeg / brew install ffmpeg），或设 FFMPEG=/path/to/ffmpeg")


FF = find_ffmpeg()
CFG = {}
if os.path.exists("koubo.config.json"):
    CFG = json.load(open("koubo.config.json"))
BGM_KEY = os.environ.get("BGM") or CFG.get("bgm") or "m623"
BGM_PATH = f"audio/raw/{BGM_KEY}.mp3"


def load(f):
    raw = subprocess.run([FF, "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    if not raw:
        sys.exit(f"✗ 读不出音频：{f}（ffmpeg={FF}）")
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


db = lambda x: 10 ** (x / 20)

S = json.load(open("shots.json"))
TOT = S[-1]["t0"] + S[-1]["dur"]
N = int(TOT * SR) + SR

# ---------- BGM ----------
if not os.path.exists(BGM_PATH):
    sys.exit(f"✗ 缺 BGM：{BGM_PATH}。从 assets/audio/ 拷，或改 koubo.config.json 的 bgm 字段。")
bgm = load(BGM_PATH)
if len(bgm) < N:
    bgm = np.concatenate([bgm] * (N // len(bgm) + 1))
bgm = bgm[:N]
bgm /= (np.sqrt((bgm ** 2).mean()) + 1e-9)          # 归一到 RMS=1

g = np.full(N, db(-22.0), np.float32)
stops = 0


def seg(a, b, v):
    global stops
    if v is None:
        stops += 1
    g[int(a * SR):int(b * SR)] = db(v) if v is not None else 0


if os.path.exists("audio/bgm.tsv"):
    for ln in open("audio/bgm.tsv").read().splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        a, b, v = ln.split("\t")[:3]
        seg(float(a), min(float(b), TOT), None if v.strip().lower() == "stop" else float(v))
else:
    for s in S:
        flag = (s.get("bgm") or "").strip()
        v = {"off": None, "low": -28, "high": -18}.get(flag)
        if v is None and flag != "off":
            v = {"TALK": -24, "FULL": -20}.get(s.get("mode"), -22)
        if s["i"] == 0:                                  # 冷开场低铺
            v = -26 if flag != "off" else None
        seg(s["t0"], s["t0"] + s["dur"], v)

# 平滑包络（0.35s），首尾淡入淡出
k = int(.35 * SR)
g = np.convolve(g, np.ones(k, np.float32) / k, "same")
g[:int(1.5 * SR)] *= np.linspace(0, 1, int(1.5 * SR))
fo, end = int(2.5 * SR), int(TOT * SR)
g[end - fo:end] *= np.linspace(1, 0, fo)
g[end:] = 0
out = bgm * g[:, None]
if stops < 3:
    print(f"⚠ 全片音乐全停只有 {stops} 处，标尺要求 ≥3（在镜里写 bgm:'off' 或 audio/bgm.tsv）")

# ---------- SFX ----------
MAP = {"tick": "s1125", "轻点": "s2568", "盖章": "s2182", "卡入": "s2857", "咔哒": "s1120", "提示音": "s2354",
       "骰子": "s1120", "木头": "s2182", "杂音": "s2595", "错误音": "s946", "ding": "s2867", "闷鼓": "s2299",
       "轻碰": "s2568", "撕裂": "s2946", "glitch": "s2946", "锁屏咔哒": "s2859", "纸张": "s166", "数据面板": "s166",
       "铃": "s933", "马克笔": "s1464", "拨号音": "s333", "成功音": "s2870", "落地": "s2300", "闷响": "s2303",
       "buzz": "s1031", "钥匙滑动": "s166", "闷扣": "s2299", "锁扣": "s2852", "开关": "s2585", "swoosh": "s1464"}
VOL = {"s2303": -9, "s2299": -10, "s2300": -10, "s2946": -14, "s946": -16, "s933": -16, "s2870": -14, "s2867": -14}
cache, missing = {}, set()


def sfx(key, at, vol=None, rate=1.0):
    p = f"audio/raw/{key}.mp3"
    if not os.path.exists(p):
        missing.add(key)
        return
    if key not in cache:
        a = load(p)
        a /= (np.abs(a).max() + 1e-9)
        cache[key] = a
    a = cache[key]
    if rate != 1.0:                                  # 简单变调（逐级升高的连续音效）
        idx = np.arange(0, len(a) - 1, rate)
        a = a[idx.astype(int)]
    a = a[:int(2.5 * SR)]
    if len(a) > SR:
        a = a * np.r_[np.ones(len(a) - int(.3 * SR)), np.linspace(1, 0, int(.3 * SR))][:, None]
    i = int(at * SR)
    j = min(N, i + len(a))
    out[i:j] += a[:j - i] * db(vol if vol is not None else VOL.get(key, -12))


log = []
for s in S:
    seen = {}
    for at, name in s["U"].get("sfx", []):
        key = next((v for k, v in MAP.items() if k in name), None)
        if not key:
            continue
        n = seen.get(name, 0)
        seen[name] = n + 1
        rate = 2 ** (n / 12) if name in ("开关", "提示音", "轻点", "tick") else 1.0
        if name == "tick 串":
            for r in range(8):
                sfx("s1125", s["t0"] + at + r * .07, -14, 2 ** (r / 12))
        else:
            sfx(key, s["t0"] + at, rate=rate)
        log.append(f'{s["i"] + 1:02d}\t{s["t0"] + at:7.2f}s\t{name}\t{key}')
    if s.get("tin") not in ("cut", None, "") and s["i"] > 0:      # 非硬切转场：一声轻 swoosh
        sfx("s1464", s["t0"] - .12, -22)
        log.append(f'{s["i"] + 1:02d}\t{s["t0"] - .12:7.2f}s\t转场 swoosh\ts1464')
    elif s["i"] > 0 and not s.get("tin"):
        sfx("s1464", s["t0"] - .12, -24)
        log.append(f'{s["i"] + 1:02d}\t{s["t0"] - .12:7.2f}s\t切镜 swoosh\ts1464')

# 软限幅 + 归一
out = np.tanh(out * 1.1) / np.tanh(1.1)
out *= db(-1.0) / (np.abs(out).max() + 1e-9)
out = out[:end]
subprocess.run([FF, "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "audio/mix.wav"],
               input=out.astype(np.float32).tobytes())
open("audio/cue.tsv", "w").write("镜\t时间\t分镜音效\t文件\n" + "\n".join(log))
if missing:
    print("⚠ 缺这些音效文件，已跳过：", " ".join(sorted(missing)), "（从 assets/audio/ 拷到 audio/raw/）")
print("mix ok", len(log), "cues", round(TOT, 1), "s → audio/mix.wav")