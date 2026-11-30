#!/usr/bin/env python3
"""Qwen3TTS voice clone with ICL mode (high timbre fidelity).

WHY: gen_tts_local.py uses x_vector_only_mode=True (speaker-embedding only),
which produces a muffled/rough timbre ("粗"). ICL mode
(x_vector_only_mode=False) conditions on reference audio + exact transcript
and matches the source voice far better (F0 & spectral balance).

REQUIRED: a clean 20-30s reference AND its EXACT ASR transcript
(faster-whisper word timestamps; see references/edge-tts-hardcut-variant.md).

Usage:
    python3 gen_tts_local_icl.py \
        --script script.txt \
        --ref-audio ref_voice.wav \
        --ref-text ref_transcript.txt \
        --model-path /path/to/snapshot \
        --output-dir tts_icl \
        [--units 0,1]          # optional: only generate listed unit indices
"""
import argparse
import glob
import os

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--ref-audio", required=True)
    ap.add_argument("--ref-text", required=True)
    ap.add_argument("--model-path", required=True)
    ap.add_argument("--output-dir", default="tts_icl")
    ap.add_argument("--units", default=None, help="comma list, e.g. 0,1")
    args = ap.parse_args()

    texts = [ln.strip() for ln in open(args.script, encoding="utf-8").read().splitlines() if ln.strip()]
    want = {int(x) for x in args.units.split(",")} if args.units else None
    ref_text = open(args.ref_text, encoding="utf-8").read().strip()
    os.makedirs(args.output_dir, exist_ok=True)

    model = Qwen3TTSModel.from_pretrained(args.model_path, device_map="cpu",
                                          dtype=torch.float32, local_files_only=True)
    print("Building ICL voice-clone prompt (x_vector_only_mode=False)...")
    prompt_items = model.create_voice_clone_prompt(
        ref_audio=args.ref_audio, ref_text=ref_text, x_vector_only_mode=False)
    print(f"Prompt items: {len(prompt_items)}")

    for i, text in enumerate(texts):
        if want is not None and i not in want:
            continue
        fname = os.path.join(args.output_dir, f"unit_{i:03d}.wav")
        print(f"[{i}] {text[:40]}...", end=" ", flush=True)
        wavs, sr = model.generate_voice_clone(
            text=text, language="Chinese",
            voice_clone_prompt=prompt_items, non_streaming_mode=True)
        sf.write(fname, wavs[0], sr)
        print(f"OK ({len(wavs[0])/sr:.1f}s)")
    print("=== Done ===")


if __name__ == "__main__":
    main()
