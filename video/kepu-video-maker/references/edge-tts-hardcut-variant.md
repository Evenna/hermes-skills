# Variant: edge-tts free path + 图片硬切 (hard-cut) mode + Linux cross-platform

Absorbed from the former standalone `broll-to-video` skill. This is the **zero-API,
Linux-friendly** way to build the same class of 口播文稿→竖屏科普视频 that
`kepu-video-maker` builds. Use it when:

- You do NOT have Mantai/Seedance/local-Qwen3TTS available (e.g. running on a plain
  Linux server, no GPU, no API key), OR
- The user explicitly says **"不要 AI 视频 / 只要图片 / 图片硬切"** or wants a teaching /
  图文教程 video → skip B-roll animation entirely, hard-cut static teaching frames.

The rest of the kepu pipeline (subtitle style, BGM mixing, loudnorm, cover, archive,
publish) is unchanged — this doc only swaps the **TTS** and **画面** stages.

## Re-homed scripts (live under this skill's `scripts/`)

| script | role |
|--------|------|
| `scripts/edge_check_setup.sh`   | environment self-check (expects macOS paths — see Linux notes below) |
| `scripts/edge_tts_generate.py`  | edge-tts → `audio.mp3` + `subtitles.srt` + `timestamps.json`/`segments.json` |
| `scripts/broll_compose_video.py`| ffmpeg compose: collect `broll/*.mp4`, loop to fill audio, burn SRT, mix BGM |

## Two 画面 modes (pick one)

- **B-roll 拼贴模式 (default when Mantai available):** use the `gbro-collage-broll` skill
  for 半调纸拼贴 5-second clips → Mantai gpt-image-2 静帧 → Seedance 组装动画. Costs API.
- **图片硬切模式 (zero-API):** one static 1080×1920 teaching frame per segment, PIL-drawn,
  `ffmpeg -loop 1 -t <dur>` + concat hard-cut. **This is the most reliable path on a plain
  Linux server** — edge-tts + PIL(swap font) + ffmpeg, all local, no API cost.

## Step 1 — TTS via edge-tts (free, no key)

```bash
$PYTHON scripts/edge_tts_generate.py \
  --text <project>/script.txt --out-dir <project> \
  --voice zh-CN-XiaoxiaoNeural --rate +50%
```

Voices: `zh-CN-XiaoxiaoNeural`(女·科普默认), `zh-CN-YunxiNeural`(男·活泼),
`zh-CN-YunyangNeural`(男·播音), `zh-CN-XiaoyiNeural`(女·温柔), `zh-CN-YunjianNeural`(男·沉稳).
**Default rate `+50%` (1.5×) for all videos — not natural speed.**

Outputs: `audio.mp3`, `subtitles.srt` (≤18 chars/line, comma-split), `timestamps.json`.

### edge-tts ≥7.x has NO WordBoundary
7.2.x emits only `audio` + `SentenceBoundary` events (offset/duration in 100ns ticks → ×1e-7
for seconds). The old WordBoundary per-char timeline returns empty and degrades to
even-split subtitles. Correct approach: greedy "sentence→paragraph" match on SentenceBoundary
to get per-segment start/end (→`segments.json`); then split SRT by comma into ≤18-char chunks,
allocating time proportional to sentence length.

## Step 2 — 图片硬切 frames

1. Split by `segments.json` (or even-split audio duration); one 1080×1920 frame per segment.
2. PIL-draw white teaching cards (title + bullets + body card); may `img.paste` existing article art.
3. Compose: per segment `-framerate 30 -loop 1 -t <dur> -i frames/sN.png`, unify with
   `scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:color=white`, `concat`,
   then burn subtitles + mix BGM.

**Iterate切换密度 without re-running TTS:** rebuild sentence-level timeline from existing
`subtitles.srt` + `script.txt` — SRT chunks (comma-split) don't align to sentences, so
concatenate all chunk text into one string, build a char→chunk map, locate each script
sentence via `str.find` (NOT greedy prefix match — greedy throws IndexError), merge into N
scenes → new `segments.json`. Audio/subtitles untouched.

### Frame text-layout QC (no vision model)
- Subtitle band (`render_subtitle`, font 52, margin_bottom 200) occupies y≈1500–1730 → **all
  frame content must stop above y≈1460**. Flag any box with `y+h>1460`.
- OCR pixel boxes via Swift + macOS Vision (origin top-left: `x=b.origin.x*W`,
  `y=(1-b.origin.y-b.size.height)*H`). Overlap = `intersection/min(area_a,area_b) > 12%`.
  OCR false-positives: merges vertically-adjacent lines (<10px); real-screenshot internal
  lines are fine.
- Layout traps: (1) a `center_text` helper fixed at W/2 makes two-column text fully overlap —
  position by each card's own center; (2) last body line's bottom must clear the card edge;
  (3) a pasted screenshot's INTERNAL text can also land in the bottom band — shrink & raise;
  (4) don't anchor captions at `card_bottom+36` (falls into subtitle band).

### Finding real tutorial screenshots (no vision model)
1. Crawl the official/tutorial article HTML; regex-extract image URLs **in document order**
   (do NOT `sort -u` — it desyncs image↔context). Download all.
2. Match each image to its preceding ~500-char context for keywords.
3. OCR-confirm content: `swift /tmp/ocr.swift <image>` (`VNRecognizeTextRequest`,
   languages zh-Hans+en-US, ~20 lines).
4. Paste confirmed shots via a `screenshot_card()` (white card + red-dot caption「真实截图·…」).
5. No real screenshot? Build a "忠实还原" 示意帧 from real icons + real metadata + real UI copy,
   and honestly label「界面示意·按真实 XX 还原」 — never substitute an unrelated screenshot.

## Step 3 — compose (edge/hard-cut path)

```bash
$PYTHON scripts/broll_compose_video.py \
  --broll-dir <project>/broll --audio <project>/audio.mp3 \
  --srt <project>/subtitles.srt --out <project>/final.mp4 \
  --bgm <bgm.wav> --bgm-volume 0.03
```

Subtitle style is the shared kepu style: **white box bg + bold black Heiti**, font 52,
margin_bottom 200, pad_x 60, pad_y 40. **amix trap:** must pass
`amix=inputs=2:duration=first:dropout_transition=0:normalize=0` or the voice gets压扁.
BGM ≤0.05 (default 0.03). Program-synth BGM when no royalty-free track: soft piano pad
(chord long-tones + low-pass noise) or 参数化欢快 C-major I–V–vi–IV @100BPM Karplus-Strong.

## Linux cross-platform notes (this pipeline was authored on macOS)

Hard-coded macOS paths/fonts WILL fail on a Linux server — replace:

1. **Python path** — the scripts hard-code a macOS `python3`; use system `python3` (≥3.10).
   `edge_check_setup.sh` will report `[FAIL] Python not found at /Users/...` — expected, ignore it.
2. **CJK font** — `STHeiti Medium` / `Hiragino` are macOS-only. Use **`Noto Sans CJK SC`**
   (`fc-list | grep -i "noto.*cjk sc"`, e.g. `/usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Medium.otf`)
   or `FandolHei` for subtitle burn, PIL frames, and `render_subtitle`. Otherwise 方块/乱码.
3. **edge-tts networking** — needs Microsoft TTS. Even on a censored server where Bing/Google
   are blocked, edge-tts often still connects — test it
   (`edge-tts --text "测试" --voice zh-CN-XiaoxiaoNeural --write-media /tmp/t.mp3` then `ffprobe`
   duration>0) rather than assuming it's unavailable.
4. **Feasibility ladder on Linux:** ✅ 图片硬切 (edge-tts+PIL+ffmpeg, zero-cost, most reliable);
   ❌ 拼贴 B-roll (needs Mantai key); ❌ voice-clone Qwen3TTS (needs local model); ❌ 小红书发布 (needs cookie).

## Cross-link
Full kepu pipeline (voice-cloned TTS, collage/realistic B-roll, cover, archive, publish):
the main `SKILL.md`. Collage visual step: `gbro-collage-broll` skill. Script-writing craft:
`ai-kepu-oral-script`.
