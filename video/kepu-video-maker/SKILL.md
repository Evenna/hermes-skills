---
name: kepu-video-maker
description: "Convert an article or topic into a short, engaging educational vertical video (科普短视频) under 2 minutes. Full pipeline: hook-driven script writing (<2min, no jargon), TTS (local Qwen3TTS voice cloning, free + offline), B-roll image generation (editorial halftone paper-collage or realistic style, via Mantai gpt-image-2), precise video composition with ffmpeg, subtitle rendering (white-bg black-text Heiti 52px), audio enhancement, BGM mixing (with loudnorm normalization), speed adjustment, user approval, video cover generation (Mantai gpt-image-2 editorial collage), local archiving, and Xiaohongshu publishing. Produces a 1080x1920 vertical MP4 ready for social media. CRITICAL: Must use THIS skill, not broll-to-video. Must generate a proper cover image BEFORE publishing — never use auto-extract from video frame. Must archive final approved video to ~/Downloads/每日发布视频/."
agent_created: true
---

# 科普短视频制作 (Kepu Video Maker)

## Overview

Produce a short, engaging 1080x1920 vertical educational video (under 2 minutes) from an article or topic. The pipeline covers fourteen stages: script writing (hook-driven, no jargon, <2min), TTS generation (local Qwen3TTS voice cloning), B-roll image generation, image-to-video conversion, diagram creation, video composition, subtitle rendering (white-bg black-text Heiti 52px), audio enhancement, BGM mixing (with loudnorm), final export with speed adjustment, user approval, video cover generation (Mantai gpt-image-2 editorial collage, MANDATORY before publishing), local archiving to ~/Downloads/每日发布视频/, and Xiaohongshu publishing with cover.

## When to Use

- User wants to create an educational/explainer video (科普视频) from an article, topic, or text
- User wants to turn written content into a short vertical video with voiceover + subtitles + BGM
- User mentions making a video, 视频制作, 文章转视频, or similar
- User asks for 图片硬切 / edge-tts / "不要 AI 视频" / a zero-API teaching video, or you're on a
  plain Linux server with no Mantai/Seedance/local-Qwen3TTS → use the **edge-tts + 图片硬切
  variant** (see below), which is the merged-in former `broll-to-video` path.

## Variant: edge-tts free path + 图片硬切 (zero-API, Linux-friendly)

This skill absorbed the former standalone **`broll-to-video`** skill. When you lack Mantai/
Seedance/voice-clone TTS, or the user explicitly wants **图片硬切 / 只要图片 / 不要 AI 视频 / a
图文教程 video**, swap the TTS and 画面 stages for the free edge-tts + static-frame hard-cut
path. Everything else (subtitle style, BGM/loudnorm, cover, archive, publish) stays the same.
Full workflow, re-homed scripts (`scripts/edge_tts_generate.py`, `scripts/broll_compose_video.py`,
`scripts/edge_check_setup.sh`), frame-layout QC, real-screenshot sourcing, and the **Linux
cross-platform font/path fixes** live in **`references/edge-tts-hardcut-variant.md`**.

## Pipeline Stages

### Stage 1: Script Writing (口播文稿)

**CRITICAL: Short, hook-driven, no jargon.** The video must be under 2 minutes total. This is an engaging short video for social media, not a classroom lecture.

Write a spoken-word script that grabs attention immediately and keeps it. Key principles:

- **Total target: under 2 minutes** (ideally 40-90s after speed adjustment). The raw script should target ~80-120s of spoken content at normal speed.
- **No jargon, no theory**: Don't explain concepts, don't define terms, don't teach principles. Show the amazing result and tell the viewer how to get it.
- **Hook-driven structure**:
  - 0-5s: Pain point hook (make the viewer feel the problem)
  - 5-15s: Amplify the pain (why existing solutions suck)
  - 15-30s: Show the magic (the tool/solution, what it does, the jaw-drop moment)
  - 30-50s: How to do it (concrete, actionable, 1-2-3 steps)
  - 50-65s: Results + social proof (what you get, why it's awesome)
  - 65-80s: Closing CTA (call to action, make them want to try)
- **Every sentence is a hook**: No filler, no transitions, no "接下来让我们看看". Keep it punchy.
- Use plain language; write like you're telling a friend something cool, not giving a presentation
- Split into 15-20 short segments (3-5s each) for precise subtitle alignment
- Read it out loud to check flow — if it sounds like a textbook, rewrite it

**Script quality checklist** (must pass ALL):
- [ ] Under 120s at normal speaking speed
- [ ] First 5 seconds makes the viewer feel the pain point
- [ ] Zero jargon terms without immediate plain-language explanation
- [ ] At least one "wow" moment (a result or number that surprises)
- [ ] Clear "how to do it" section (so viewer feels empowered)
- [ ] Ends with a strong CTA
- [ ] No filler words, no "大家好欢迎来到", no academic transitions

### Stage 2: TTS Generation (Local Qwen3TTS Voice Cloning — MANDATORY)

**ALWAYS use the local Qwen3TTS model for voice-cloned TTS.** This is a fully offline, free solution — no API keys, no rate limits, no network dependency. The model runs on CPU (~2.4GB disk) and clones the user's voice from a reference audio sample.

**Model**: Qwen3-TTS-12Hz-0.6B-Base (Apache 2.0 license, ~2.4GB)
**Python binary**: `/Users/evennazhang/.workbuddy/binaries/python/envs/default/bin/python3` (managed Python 3.13 with `qwen-tts` package installed)
**Default model path**: Set by user at first use; typically under `~/.cache/huggingface/` or a custom path

**Prerequisites**:
- `qwen-tts` package installed in managed Python 3.13 env
- Model downloaded locally (auto-downloaded on first use, or set `--model-path` to snapshot dir)
- Reference voice WAV file (5-10s, mono, clean speech)

**Steps**:

1. Generate per-sentence TTS audio with voice cloning:
   ```bash
   /Users/evennazhang/.workbuddy/binaries/python/envs/default/bin/python3 \
       scripts/gen_tts_local.py \
       --script script.txt \
       --ref-audio /path/to/ref_voice.wav \
       --model-path /path/to/qwen3tts_model \
       --output-dir tts/
   ```

2. Script auto-generates:
   - `tts/seg_000.wav` ... `tts/seg_NNN.wav` — individual TTS segments (WAV 24000Hz)
   - `tts/full_audio.wav` — concatenated full audio
   - `tts/subtitles.srt` — SRT with one entry per sentence (already sentence-level!)

**Key differences from Fish Audio (old approach)**:
- **No API key needed** — fully local, no FISH_API_KEY
- **No rate limits** — generate as much as you want
- **Output is WAV** (not MP3) — higher quality, but larger files. ffmpeg handles conversion in later stages.
- **Subtitles are already sentence-level** — the script splits by sentence internally, so the output SRT is ready to use. Stage 2.5 (`split_sentences.py`) is still available for further refinement if needed, but is usually unnecessary.
- **CPU only** — MPS was unstable on macOS. Model loads in ~10-30s on first use, then stays in memory.

**If the local model is unavailable** (not installed, model not downloaded): warn the user and suggest either:
1. Setting up the local model: `pip install qwen-tts` and download the model
2. Falling back to the old Fish Audio API (`references/gen_tts_fish_fallback.py`), but this requires `FISH_API_KEY` and network access. This is a last resort.

### Stage 2.5: Sentence-Level SRT Splitting (Optional)

The `gen_tts_local.py` script already splits by sentence internally, so the output SRT is sentence-level by default. In most cases, **this stage can be skipped**.

However, if you need finer control (e.g., splitting long sentences at commas, or using the Fish Audio fallback which produces coarse SRT), use the split script:

```bash
python3 scripts/split_sentences.py tts/subtitles.srt tts/subtitles_sentences.srt
```

**Algorithm**:
- Split on Chinese sentence-ending punctuation: `。！？：，`
- Merge very short fragments (<3 chars) with the previous sentence
- Allocate time proportionally: `sentence_duration = segment_duration × (sentence_chars / total_chars)`
- Minimum 0.8s per sentence (too short → unreadable)
- Clamp to segment boundary

**CRITICAL**: After splitting, the number of SRT entries changes (e.g., 12 segments → 72 sentences). The IMAGE_MAP in Stage 5 must have exactly one entry per sentence, not per segment. See Stage 5 for details.

**Example output**:
```
Split 12 entries into 72 sentence-level entries.
   1 [00:00.000 -> 00:01.612] 谷歌最近又搞了个大新闻...
   2 [00:01.612 -> 00:02.981] 推出了一个叫Gemini Robotics 2...
  ...
```

### Stage 3: B-roll Image Generation

Choose the visual style based on the content type:

- **Collage style (拼贴风)**: Default for abstract concepts, metaphors, process explanations, and thought experiments. Uses editorial halftone paper-collage from `gbro-collage-broll`.
- **Realistic style (写实风)**: For real-world case studies, product demos, actual screenshots, or when talking about real companies/products/events. Search online for real screenshots/photos, or generate realistic-style images via Mantai.

#### Picking the Right Style

| Content type | Style | Reason |
|-------------|-------|--------|
| Abstract concept (e.g., "what is AI") | Collage | Metaphor works better than literal |
| Process/methodology (e.g., "how RL works") | Collage | Diagrammatic, step-by-step |
| Real case study (e.g., "Google's Gemini Robotics") | Realistic | Real product, real screenshots |
| Product demo/review (e.g., "iPhone 16 camera") | Realistic | Need to show the actual product |
| Historical event (e.g., "Deep Blue vs Kasparov") | Realistic | Period photos, real context |
| Thought experiment (e.g., "what if AI replaces jobs") | Collage | Abstract, metaphorical |

**Rule of thumb**: If you're talking about something that actually exists and has visual documentation, use realistic images. If you're explaining an abstract concept, use collage.

#### Style A: Collage (Halftone Paper-Collage)

#### Visual Style Specification

Every B-roll image must follow this design language:

- **Background**: perfectly flat, bold color field (solid hex color) with subtle uncoated paper fiber texture
- **Main subject**: black-and-white halftone photographic cut-outs (printed dot pattern visible)
- **Accents**: selective colored cardstock pieces (red, yellow, cyan, orange, purple, cream white) — used sparingly for information hierarchy, not decoration
- **Edges**: crisp machine-cut edges, thin warm-cream paper keylines
- **Shadows**: soft, low-opacity physical drop shadows
- **Grain**: fine uncoated-paper fiber texture
- **NO**: typography, readable letters, numerals, logos, watermarks, UI, subtitles, glossy 3D, photoreal environments

#### Color Semantics

Choose background color based on the segment's emotional tone:

| Color | Hex (approx) | Use for |
|-------|-------|---------|
| 焦橙 (burnt orange) | #D2691E | Time, labor, urgency |
| 芥末黄 (mustard yellow) | #D4A017 | Tools, warning, experience loss |
| 墨绿 (dark green) | #2D5016 | Cognition, aesthetics, system reset |
| 深紫 (deep purple) | #4B0082 | Standards, accumulation, long-term memory |
| 青绿 (teal) | #008080 | Judgment, collaboration, automation |
| 钴蓝 (cobalt blue) | #0047AB | Tech, AI, intelligence (use sparingly) |
| 奶油白 (cream) | #F5E6D3 | Clean slate, contrast, calm |

Keep "same design language, different background colors" across all segments in one video.

#### Visual Metaphor Design

For each segment, design a visual metaphor — NOT a literal illustration:

1. Extract: core meaning, emotion, action verb, visual metaphor (machine/clock/film/archive/console/funnel/track/chess piece)
2. Limit to 3–6 key objects per image (too many = weak semantics + unstable generation)
3. One metaphor per image; don't cram multiple ideas

#### Image Generation

Use **Mantai gpt-image-2** (via `generate-multimodal-media` skill) for best collage quality:

```bash
cd ~/.workbuddy/skills/generate-multimodal-media && python scripts/manta_media.py image \
  --prompt "<collage prompt>" \
  --size 1024x1536 \
  --quality high \
  --out <project>/images/01-hook.png
```

**Prompt template** (adapt per segment):

```text
Use case: editorial illustration
Asset type: final still frame for a 9:16 vertical educational video B-roll
Primary request: Create a finished editorial paper-collage image expressing [VISUAL METAPHOR].
Scene/backdrop: perfectly flat [COLOR] paper field [HEX] with subtle uncoated paper fiber.
Style/medium: premium editorial stop-motion paper collage; black-and-white halftone photographic cut-outs mixed with selective [ACCENT COLOR] colored cardstock.
Composition/framing: vertical 9:16 locked poster frame; central subject within the middle 70 percent; generous clean color-field negative space; 3-6 large separable paper groups.
Materials/textures: visible printed halftone dots, crisp machine-cut edges, thin warm-cream paper keylines, soft low-opacity physical drop shadows, fine paper grain.
Constraints: [METAPHOR MUST BE INSTANTLY READABLE].
Avoid: no typography, no readable letters, no numerals, no logos, no watermark, no UI, no subtitles, no glossy 3D, no photoreal environment, no clutter.
```

#### Style B: Realistic (写实风)

Generate or source realistic images for real-world content. Use this when the video discusses actual products, companies, events, or people.

##### Searching for Real Images

Use WebSearch to find real screenshots, product photos, or press images:

```text
"<product/company name> official screenshot"
"<company name> product demo"
"<event name> photo"
"<product name> real photo"
```

**Prioritize**: official press kits, product pages, Wikipedia, and reputable tech media (The Verge, TechCrunch, etc.). Avoid watermarked stock photos.

##### Generating Realistic Images

If no suitable real image is found, generate a realistic-style image via Mantai gpt-image-2:

```bash
cd ~/.workbuddy/skills/generate-multimodal-media && python scripts/manta_media.py image \
  --prompt "<realistic prompt>" \
  --size 1024x1536 \
  --quality high \
  --out <project>/images/03-case-study.png
```

**Realistic prompt template**:

```text
Use case: educational video B-roll
Asset type: final still frame for a 9:16 vertical video
Primary request: [Describe what to show — product, scene, interface, etc.]
Style: photorealistic, clean lighting, professional product photography style
Composition: vertical 9:16, centered subject, clean background, no clutter
Constraints: No text, no logos, no watermarks, no UI elements unless they ARE the subject
Avoid: cartoon, illustration, vector art, 3D render, collage, abstract
```

**Realistic prompt examples**:

- "A robot arm performing a precision assembly task in a clean factory, photorealistic, professional lighting, shallow depth of field"
- "Close-up of a smartphone screen showing a map navigation app, realistic UI, natural hand holding the phone, soft daylight"
- "A server rack in a data center with blinking LED lights, professional IT photography, cool blue tones"

##### When to Mix Styles

It's OK to mix collage and realistic images in the same video. For example:
- Hook → Collage (abstract teaser)
- What is it → Collage (concept explanation)
- Real case study → Realistic (product screenshots)
- How it works → Collage (diagram)
- Closing → Collage (metaphor)

Just ensure the transition is smooth — don't alternate every frame. Group same-style images together.

#### Collage Style Details (Reference)

If Mantai API is unavailable, use the built-in ImageGen tool with the same prompt template. Quality will be slightly lower but the collage style still works.

#### Fallback: ImageGen (Collage)

If Mantai API is unavailable, use the built-in ImageGen tool with the same prompt template. Quality will be slightly lower but the collage style still works.

#### For Diagrams/Data Charts

When a segment needs a data chart or architecture diagram (e.g., model comparison, success rate), generate it with Python (matplotlib/Pillow) in the SAME color palette as the collage images — flat color field background, simple geometric shapes, no grid lines. This keeps visual consistency.

### Stage 4: Image-to-Video Conversion

Convert static images to 5-10s video clips. Two approaches:

#### Approach A: Seedance i2v (if available)

Use Seedance image-to-video API. **Critical limitations discovered:**
- Does NOT support `resolution` or `camera_fixed` parameters
- Some images output at 720x1280, cropping content from original 832x1216
- **For diagrams/schematics**: use static frames instead (Approach B) to avoid cropping

#### Approach B: Static Frame Video (for diagrams)

For diagrams, architecture diagrams, or any image where full visibility is critical, convert to a static video clip with ffmpeg:

```bash
ffmpeg -y -loop 1 -i diagram.png -c:v libx264 -t 10 -pix_fmt yuv420p -r 30 diagram-static.mp4
```

Script: `scripts/make_static_diagrams.py` — batch converts PNGs to static MP4 clips with proper scaling/padding.

### Stage 5: Video Composition with Precise Timing

Compose B-roll images/clips into one continuous video, each timed to match exact script segment durations. Uses the **sentence-level SRT** (from Stage 2.5) for precise subtitle timing.

Script: `scripts/compose_video.py` — the core composition script. Supports two modes:

#### IMAGE mode (recommended for collage B-roll)

Directly composes from static images, one per SRT entry. This is the simplest and most reliable approach for collage-style B-roll:

```bash
python3 scripts/compose_video.py \
    --images-dir images/ \
    --audio tts/full_audio.wav \
    --srt tts/subtitles.srt \
    --out output/composed.mp4 \
    --image-map "01-hook.png*4,02-what-is-it.png*5,03-three-models.png*6,..."
```

The `--image-map` maps each image to N SRT entries. After Stage 2.5's sentence splitting, the SRT has many entries (e.g., 72). For each segment, repeat the segment's image for each of its sentences.

**CRITICAL — IMAGE_MAP must match SRT entry count**: The SRT has N entries (sentence-level). The `--image-map` must have exactly N entries. Mismatch causes a runtime error. For each segment, repeat the image for each of its sentences (e.g., `"01-hook.png*4"` for a 4-sentence segment).

#### B-ROLL mode (for pre-rendered video clips)

Composes from pre-rendered B-roll video clips, trimming or extending each to match segment durations:

```bash
python3 scripts/compose_video.py \
    --broll-list broll-list.txt \
    --audio tts/full_audio.wav \
    --srt tts/subtitles.srt \
    --out output/composed.mp4 \
    --auto-segments
```

**Key parameters:**
- `--images-dir`: Directory containing B-roll images (IMAGE mode)
- `--image-map`: Image-to-SRT mapping spec (IMAGE mode)
- `--broll-list`: Text file listing B-roll clip paths (B-ROLL mode)
- `--audio`: Concatenated TTS audio file
- `--srt`: Sentence-level SRT file (from Stage 2.5)
- `--margin-bottom`: Subtitle distance from bottom (default 300)
- `--font-size`: Subtitle font size (default 52)

### Stage 6: Subtitle Rendering

Render subtitles as PNG overlays using Pillow. Style specification:

- **Font**: STHeiti Medium (黑体), size 52px
- **Background**: pure white square (no rounded corners), fully opaque
- **Text**: pure black, `stroke_width=1` for slight bold simulation
- **Position**: centered horizontally, `margin_bottom` from bottom (default 300px)
- **Punctuation**: strip sentence-ending punctuation (。，？！、等)
- **Auto-wrap**: max text width = 85% of video width

Script: `scripts/burn_subtitles.py` — standalone subtitle PNG renderer. Also importable by compose_video.py.

### Stage 7-10: Post-Processing (Enhance + BGM + Speed)

All post-processing steps are combined into one script: `scripts/post_process.py`.

**Full pipeline (recommended)**: Enhancement + BGM + Speed in a single ffmpeg pass:

```bash
python3 scripts/post_process.py output/composed.mp4 \
    --bgm bgm.mp3 \
    --bgm-volume 0.19 \
    --speed 1.5 \
    --out output/final.mp4
```

**Speed only** (no BGM, no enhancement):

```bash
python3 scripts/post_process.py output/composed.mp4 \
    --speed 1.5 \
    --out output/final.mp4
```

**Enhancement + BGM only** (no speed change):

```bash
python3 scripts/post_process.py output/composed.mp4 \
    --bgm bgm.mp3 \
    --bgm-volume 0.19 \
    --out output/final.mp4
```

**What it does**:
- **Voice enhancement**: highpass, noise reduction, EQ boost at 2.5kHz and 5kHz, bass reduction, treble boost, compression
- **BGM mixing**: loop BGM, fade in 1s / fade out 2.5s, volume at 19%, auto-recalculates fade timing after speed change
- **Speed adjustment**: 1.5x default, applies to both video (`setpts`) and audio (`atempo`)

**BGM sources**:
- **Bensound** (recommended): free for commercial use, `https://www.bensound.com/bensound-music/bensound-{trackname}.mp3`
- **Pixabay Music**: free under Pixabay license

**Output specs**:
- Resolution: 1080x1920 (vertical)
- Video codec: H.264 (libx264), CRF 20, preset medium
- Audio codec: AAC, 192kbps, 44100Hz
- Container: MP4

For manual ffmpeg commands, refer to `references/ffmpeg_recipes.md`.

### Stage 11: User Approval (MANDATORY)

**CRITICAL: Always ask the user to review and approve the final video before publishing or archiving.**

After Stage 7-10 produces `output/final.mp4`, you MUST:

1. Call `present_files` to let the user preview the video
2. Explicitly ask: "Does this look good? Any adjustments needed?"
3. Allow the user to request parameter tweaks (speed, BGM volume, etc.) — these are normal and expected
4. ONLY proceed to Stage 12 (Archive) or Stage 13 (Publish) after the user says OK

**Never skip this step.** The user often needs to see the video and adjust parameters to get it right. Multiple rounds of speed/BGM tweaks are normal.

### Stage 11.5: Generate Video Cover (封面生成 — MANDATORY)

**CRITICAL: Always generate a proper cover image BEFORE publishing. Never use `--auto-cover` (first frame extraction) as the final cover.**

The video cover is the first thing viewers see in the feed — it must grab attention and clearly communicate what the video is about. Use the same editorial paper-collage style (拼贴风) as the B-roll images.

**Cover specification**:
- **Size**: 1024x1536 (will be resized to 1080x1920 for publishing)
- **Style**: Editorial halftone paper-collage, matching the video's visual language
- **Title**: The video's main title in large bold text, centered, as part of the collage design
- **Background**: Flat color paper field with decorative collage elements around the title
- **NO**: photographic realism, gradients, 3D renders, or unrelated objects

**Generation command** (via Mantai gpt-image-2):

```bash
cd ~/.workbuddy/skills/generate-multimodal-media && python scripts/manta_media.py image \
  --prompt "<cover prompt following the editorial collage template>" \
  --size 1024x1536 \
  --quality medium \
  --out <project>/cover_raw.png
```

**Cover prompt template**:

```text
Use case: ads-marketing
Asset type: Xiaohongshu video cover, portrait 9:16
Primary request: A striking cover with large bold Chinese title text centered
Scene/backdrop: Flat color paper background in cream and light warm tones, with halftone paper-collage decorative elements related to [VIDEO TOPIC] arranged around the edges
Subject: The title text is the main subject - large bold text on a dark semi-transparent banner across the center
Style/medium: Editorial paper collage with visible halftone dots, crisp cut-out edges, thin paper keylines, soft drop shadows, fine paper grain texture
Composition/framing: Portrait 9:16, title banner centered taking about 40% of height, collage elements arranged around it
Lighting/mood: Bright, energetic, creative maker vibe
Color palette: Flat cream/off-white background, warm accent colors for collage elements, dark navy banner for text, white text
Text (verbatim): "[VIDEO TITLE IN CHINESE]"
Constraints: Title text must be rendered clearly in the image, NOT as a separate overlay. The text should look like it's physically part of the paper collage design.
Avoid: No photographic realism, no gradients, no 3D renders, no unrelated objects
```

**Post-processing**: Resize to 1080x1920 for publishing:

```bash
ffmpeg -y -i cover_raw.png -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" -q:v 2 cover_xhs.jpg
```

**When publishing (Stage 13)**: Use `--cover cover_xhs.jpg` (NOT `--auto-cover`).

### Stage 12: Archive Final Video to Local Folder

After the user approves the final video, copy it to `~/Downloads/每日发布视频/` with a standardized filename.

**Folder**: `~/Downloads/每日发布视频/` (create if it doesn't exist)

**Filename format**: `MM-DD-主题标题.mp4`

Examples:
```
08-08-仓颉读书AI蒸馏书籍技能.mp4
08-07-Gemini Robotics 2.mp4
08-01-Kimi K3 Agent革命.mp4
```

**Rules**:
- Only put the **final approved** version in this folder — no intermediate versions
- Use the date the video was made/published (not necessarily today's date if it's an older video)
- Keep the title concise but descriptive
- If the user has multiple rounds of adjustments, only the LAST approved version goes here
- Overwrite any existing file with the same name (it was an older version)

**After archiving**: confirm the file path and size to the user.

### Stage 13: Publish to Xiaohongshu (MUST USE GENERATED COVER)

Publish the final video using the built-in publishing script. **CRITICAL: Always use the cover generated in Stage 11.5 (`--cover cover_xhs.jpg`). Do NOT use `--auto-cover` (which just extracts a random first frame).**

```bash
# ALWAYS use the generated cover image (NOT --auto-cover)
python3 scripts/post_video.py \
    --video output/final.mp4 \
    --cover cover_xhs.jpg \
    --title "标题" \
    --body "正文内容" \
    --topics "AI,科技"
```

**Prerequisites**: Must be authenticated with `xhs login` (from `xiaohongshu-cli`). The script uses the same cookies.

**How it works**: The `xhs` CLI only supports `--images`. `scripts/post_video.py` calls the underlying `xhs_cli` library directly to:
1. Upload cover image via `get_upload_permit(file_type="image")`
2. Upload video via `get_upload_permit(file_type="video")`  
3. Create video note via `_main_api_post("/web_api/sns/v2/note", ...)`

**Important**: Use the **final processed video** (after Stage 7-10), not the raw composed video.

## Important Lessons Learned

1. **Never stack multiple BGM layers**: Always start from a clean voiceover-only video when adding/changing BGM. Stacking BGM on top of an already-mixed video causes muddiness.

2. **Seedance i2v crops diagrams**: For any image where full visibility matters (diagrams, architecture, text-heavy images), use static frame conversion instead of i2v.

3. **Subtitle margin_bottom**: 300px is a good default for 1080x1920 video. Increase to move subtitles up, decrease to move down.

4. **amix normalize=0**: Always use this parameter when mixing voice + BGM, otherwise amix halves both volumes.

5. **Fish Audio upload size**: Trim reference audio to 25-35s mono 22kHz (~200-300KB) to avoid upload timeouts.

6. **B-roll freeze frames**: When B-roll clips are shorter than the script segment, use `tpad=stop_mode=clone:stop_duration=X` to extend with a freeze frame rather than looping (looping causes visible jumps).

7. **Collage B-roll style**: Always use the editorial halftone paper-collage style (from `gbro-collage-broll`) for B-roll images. Generate via Mantai gpt-image-2 for best quality. Design one visual metaphor per segment with 3–6 key objects on a flat color field. Never use generic flat illustrations or photorealistic images.

8. **Collage color consistency**: Pick background colors based on segment emotion (orange=urgency, purple=memory, teal=automation, etc.) but keep the same design language across all segments. Diagrams should match the same palette.

9. **Always use local Qwen3TTS for voice cloning — with ICL mode**: The user has a local Qwen3-TTS-0.6B model set up. Always use it for TTS — it's free, offline, and produces the user's cloned voice. Run with the managed Python 3.13 env (`/Users/evennazhang/.workbuddy/binaries/python/envs/default/bin/python3`). The model is ~2.4GB and runs on CPU. Only fall back to Fish Audio API (`references/gen_tts_fish_fallback.py`) if the local model is not available.
   - **CRITICAL: use ICL mode, not x-vector mode.** `gen_tts_local.py`'s default `x_vector_only_mode=True` (speaker embedding only) produces a muffled/rough timbre — users complain it sounds "粗"/不像. Use `scripts/gen_tts_local_icl.py` instead: `create_voice_clone_prompt(ref_audio, ref_text, x_vector_only_mode=False)`. ICL mode matches source F0 and spectral balance far better.
   - **Reference requirements for ICL**: 20-30s of clean continuous speech + its EXACT transcript. Get the transcript via faster-whisper word timestamps (`pip install faster-whisper`; `WhisperModel("small", device="cpu", compute_type="int8")` with `word_timestamps=True`, `vad_filter=True`), then rebuild the ref text by joining word tokens inside the chosen window — the transcript must match the audio 1:1. Use the user's own published videos (e.g. `~/Downloads/每日发布视频/*/video.mp4` — extract audio with `ffmpeg -ar 24000 -ac 1`), pick the window with highest voiced ratio (85%+ is ideal).
   - **QC the clone before mass-generating**: run `scripts/pitch_scan.py` on ref vs a test unit — median F0 should be within ~15Hz of the reference (e.g. ref 264Hz → clone 250-270Hz). Also compare high-frequency energy (>6kHz ratio): x-vector clones show ~1/5 of the reference's HF ratio (dull/rough); ICL clones match it.
   - **Volume**: use `volume=+3dB,alimiter=limit=0.85` instead of a flat +9dB boost — a flat boost also amplifies the clone's breath/noise floor and makes it sound harsh.

10. **Split SRT into sentence-level entries**: The per-segment SRT from gen_tts_fish.py has one entry per segment, which displays a long block of text. This is unreadable. Always run `split_sentences.py` to split each segment into individual sentences with proportional time allocation. A 12-segment script typically becomes ~70 sentence-level entries.

11. **IMAGE_MAP must match SRT entry count**: After sentence splitting, the SRT has N entries. The IMAGE_MAP in compose.py must have exactly N entries — one per sentence, not one per segment. For each segment, repeat its image for each sentence (e.g., `"01-hook.png*4"` for a 4-sentence segment). Mismatch causes a runtime error.

12. **Use post_process.py for all post-processing**: Never run ffmpeg commands manually for enhancement, BGM, or speed. Use `scripts/post_process.py` which combines all steps into a single ffmpeg pass, avoiding re-encoding and quality loss. The script auto-calculates BGM fade timing after speed changes.

13. **Xiaohongshu video publishing**: The `xhs` CLI only supports `--images`. Use `scripts/post_video.py` (bundled in this skill) which calls the xhs_cli library directly to upload and publish video notes. The script handles cover upload, video upload, and note creation in 3 steps.

14. **Choose image style based on content**: Collage (拼贴风) for abstract concepts and metaphors; Realistic (写实风) for real case studies, products, and events. Search online for real screenshots when talking about actual products/companies. Mix styles within a video is OK but group same-style images together.

15. **Realistic images from WebSearch**: When the video discusses real-world cases (e.g., "Google's Gemini Robotics"), search for real screenshots, product photos, or press images on the web. If nothing suitable is found, generate a realistic-style image via Mantai with a photorealistic prompt (no collage, no illustration).

16. **BGM LOUDNESS — MUST normalize before mixing**: BGM source files often have wildly different loudness than voice audio. For example, a piano BGM might be -8.5 LUFS (pop music level) while the cloned voice is -26 LUFS (speech level) — a 17.5 dB gap. Even at 5% volume, the BGM will still overpower voice. The `post_process.py` script now includes `loudnorm=I=-26:TP=-1.5:LRA=11` in the BGM chain to normalize BGM to voice level BEFORE applying volume. **Never bypass this** — if the user says "BGM is still too loud", the problem is likely a loudness mismatch, not the volume parameter. BGM volume should now be set relative to normalized voice (0.05-0.10 is typically appropriate).

17. **Short video format — under 2 minutes, hook-driven, no jargon**: We are making engaging social media shorts, not educational lectures. The old 130-170s target produced 7-minute videos that lost viewer attention. New target: raw script 80-120s → after 1.5x-1.8x speed → 40-80s final. Every second must earn its place. Cut all jargon, all theory, all "hello welcome to my channel". Start with a pain point, show the magic, tell them how to do it, end with a CTA. See Stage 1 for the full spec.

18. **This skill is the single umbrella for 口播文稿→科普视频**: The former `broll-to-video` skill has been merged into this one (see the "Variant: edge-tts free path + 图片硬切" section). For voice-cloned/Mantai-collage videos use the main pipeline; for zero-API/Linux/图片硬切 videos use the edge-tts variant. Do NOT skip stages or use shortcuts; if you load this skill, follow it.

19. **Every pipeline step matters**: The user has carefully tuned every parameter — voice cloning model, subtitle font/size/color/position, BGM volume, speed, audio enhancement chain. Don't change any of these without explicit user request. If you're unsure, check the SKILL.md and the script source code — they are the source of truth.

20. **Final video archiving is REQUIRED**: After user approval, always copy the final video to `~/Downloads/每日发布视频/` with the standardized `MM-DD-主题.mp4` naming. Only the final approved version goes there. See Stage 12 for the full spec.

22. **NEVER claim AI can publish to Xiaohongshu**: Xiaohongshu's platform policy explicitly bans content about "AI托管发文" (AI-hosted publishing). If your video script or body text says anything like "一键发布小红书", "AI帮你发布", or "自动发小红书", the note WILL be flagged and taken down. Rephrase to emphasize the user does the publishing themselves — e.g., "导出成片，直接发小红书" or "做好视频，自己发小红书". Describe AI as a video creation assistant, not a publishing automation tool. This applies to BOTH the video script (audio) and the body text.

23. **Video cover is MANDATORY — do NOT use auto-cover**: Always generate a proper editorial paper-collage cover image (Mantai gpt-image-2, 1024x1536) BEFORE publishing. The cover must have the video title as large bold text centered, in the same collage style as the B-roll images. Using `--auto-cover` (first frame extraction) is NOT acceptable — the first frame of the video is not designed as a cover and will look unprofessional. Generate the cover in Stage 11.5, resize to 1080x1920 JPG, and pass with `--cover` when publishing. See Stage 11.5 for the full spec and prompt template.

## File Structure

```
project/
├── script.txt                    # 口播文稿
├── segments.txt                  # Segment timing breakdown
├── tts/
│   ├── full_audio.wav            # Concatenated TTS audio (WAV 24000Hz)
│   ├── subtitles.srt             # SRT: sentence-level (from gen_tts_local)
│   ├── subtitles_sentences.srt   # SRT: further refined (optional, from split_sentences)
│   └── seg_000.wav ... seg_NNN.wav  # Individual TTS segments
├── images/
│   ├── 01-hook.png               # B-roll source images (collage or realistic style)
│   └── ...
├── broll/
│   ├── 01-hook.mp4               # B-roll video clips (optional, i2v or static)
│   └── ...
├── broll-list.txt                # List of B-roll clip paths (optional)
├── bgm.mp3                       # Background music (optional)
└── output/
    ├── composed.mp4              # Raw composed video (Stage 5)
    └── final.mp4                 # Final video (Stage 7-10, ready for publishing)
```
