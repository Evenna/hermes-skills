# HeartMuLa — Local Open-Source Music Generation

HeartMuLa is an Apache-2.0 music foundation model family that generates full songs from lyrics + tags. Open-source Suno alternative. Runs locally on GPU.

Components: **HeartMuLa** (3B/7B LM), **HeartCodec** (12.5Hz music codec), **HeartTranscriptor** (Whisper-based lyrics transcription), **HeartCLAP** (audio-text alignment).

## Hardware Requirements
- Minimum: 8GB VRAM with `--lazy_load true`
- Recommended: 16GB+ VRAM single-GPU
- Multi-GPU: `--mula_device cuda:0 --codec_device cuda:1`
- 3B model with lazy_load peaks at ~6.2GB VRAM

## Installation

```bash
git clone https://github.com/HeartMuLa/heartlib.git && cd heartlib
uv venv --python 3.10 .venv && . .venv/bin/activate
uv pip install -e .

# Fix dependency conflicts (Feb 2026+)
uv pip install --upgrade datasets transformers
```

### Required Source Patches (for transformers 5.x)

**Patch 1** — `src/heartlib/heartmula/modeling_heartmula.py`, `setup_caches` method, after `reset_caches` try/except block and before `with device:`:
```python
from torchtune.models.llama3_1._position_embeddings import Llama3ScaledRoPE
for module in self.modules():
    if isinstance(module, Llama3ScaledRoPE) and not module.is_cache_built:
        module.rope_init()
        module.to(device)
```
*Why*: `from_pretrained` loads on meta device; RoPE cache never rebuilds after weights land on real device.

**Patch 2** — `src/heartlib/pipelines/music_generation.py`: add `ignore_mismatched_sizes=True` to BOTH `HeartCodec.from_pretrained()` calls (eager load in `__init__` and lazy load in `codec` property).
*Why*: VQ codebook `initted` buffers have shape `[1]` in checkpoint vs `[]` in model — safe to ignore.

### Download Checkpoints
```bash
hf download --local-dir './ckpt' 'HeartMuLa/HeartMuLaGen'
hf download --local-dir './ckpt/HeartMuLa-oss-3B' 'HeartMuLa/HeartMuLa-oss-3B-happy-new-year'
hf download --local-dir './ckpt/HeartCodec-oss' 'HeartMuLa/HeartCodec-oss-20260123'
```
All three can download in parallel. Total: several GB.

## Usage

```bash
python ./examples/run_music_generation.py \
  --model_path=./ckpt --version="3B" \
  --lyrics="./assets/lyrics.txt" \
  --tags="./assets/tags.txt" \
  --save_path="./assets/output.mp3" \
  --lazy_load true
```

### Input Format

**Tags** (comma-separated, no spaces): `piano,happy,wedding,synthesizer,romantic`

**Lyrics** (use structural brackets, same as Suno):
```
[Intro]
[Verse]
Your lyrics here...
[Chorus]
Chorus lyrics...
```

### Key Parameters
| Parameter | Default | Notes |
|-----------|---------|-------|
| `--max_audio_length_ms` | 240000 | 4-minute max |
| `--temperature` | 1.0 | Sampling temp |
| `--cfg_scale` | 1.5 | Guidance scale |
| `--lazy_load` | false | Saves VRAM on 8GB GPUs |
| `--codec_dtype` | float32 | Keep fp32 — bf16 degrades quality |

RTF ≈ 1.0 (4-minute song takes ~4 minutes on GPU). Output: MP3, 48kHz stereo, 128kbps.

## Pitfalls
1. **Do NOT use bf16 for HeartCodec** — degrades audio quality. Always fp32.
2. **Tags may be ignored** — known issue (#90). Experiment with ordering.
3. **Linux/CUDA only** — Triton not available on macOS.
4. **RTX 5080 incompatibility** reported upstream.
5. CPU mode: extremely slow (30-60+ min/song). Use cloud GPU or https://heartmula.github.io/ instead.

## Links
- Repo: https://github.com/HeartMuLa/heartlib
- Models: https://huggingface.co/HeartMuLa
- Paper: https://arxiv.org/abs/2601.10547
- License: Apache-2.0
