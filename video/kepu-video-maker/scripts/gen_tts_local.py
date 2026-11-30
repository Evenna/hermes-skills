#!/usr/bin/env python3
"""
Generate voice-cloned TTS using local Qwen3TTS 0.6B model.

Replaces the Fish Audio API approach with a fully local, free solution.
Outputs per-segment WAV files, concatenated full audio, and SRT subtitles.

Usage:
    python3 gen_tts_local.py \
        --script script.txt \
        --ref-audio ref_voice.wav \
        --model-path /path/to/qwen3tts_model \
        --output-dir tts

The model is ~2.4GB and runs on CPU (MPS was unstable on macOS).
First run will take a few seconds to load the model into memory.

Python binary: /Users/evennazhang/.workbuddy/binaries/python/envs/default/bin/python3
"""

import argparse
import os
import re
import sys

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


def split_sentences(text: str, min_len: int = 3) -> list[str]:
    """Split text into sentences, merging short segments."""
    sentences = re.split(r"(?<=[。！？；\n])", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    segments = []
    for s in sentences:
        if len(s) >= min_len:
            segments.append(s)
        elif segments:
            segments[-1] += s
        else:
            segments.append(s)
    return segments


def merge_to_paragraphs(
    segments: list[str],
    target_chars: int = 60,
    max_chars: int = 120,
) -> list[list[str]]:
    """
    Merge sentences into larger paragraphs for more natural TTS prosody.

    Qwen3TTS generates each call independently, so generating individual
    sentences causes abrupt transitions and crackling at segment boundaries.
    Merging into paragraphs lets the model handle intra-paragraph prosody
    naturally. Only paragraph boundaries need manual crossfade/silence.

    Args:
        segments: List of sentence strings.
        target_chars: Target paragraph size in characters (soft).
        max_chars: Maximum paragraph size (hard limit).

    Returns:
        List of paragraphs, each paragraph is a list of sentence indices.
    """
    paragraphs = []
    current_chars = 0
    current_group = []

    for i, seg in enumerate(segments):
        seg_len = len(seg)
        # Start new paragraph if adding this sentence would exceed max_chars
        # AND we already have content in the current one
        if current_group and current_chars + seg_len > max_chars:
            paragraphs.append(current_group)
            current_group = []
            current_chars = 0
        # Start new paragraph if current is already at target and next is a
        # natural break point (sentence starts with transition word)
        if current_group and current_chars >= target_chars:
            transition_words = ["但", "不过", "然而", "可是", "所以", "因此", "最后", "总之", "第一步", "第二步", "第三步", "第四步", "第五步"]
            if any(seg.startswith(w) for w in transition_words):
                paragraphs.append(current_group)
                current_group = []
                current_chars = 0

        current_group.append(i)
        current_chars += seg_len

    if current_group:
        paragraphs.append(current_group)

    return paragraphs


def format_srt_time(ms: int) -> str:
    """Format milliseconds to SRT timestamp: HH:MM:SS,mmm"""
    h = ms // 3600000
    m = (ms // 60000) % 60
    s = (ms // 1000) % 60
    ms_part = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms_part:03d}"


def main():
    parser = argparse.ArgumentParser(description="Local Qwen3TTS voice-cloned TTS")
    parser.add_argument("--script", required=True, help="Path to script text file")
    parser.add_argument("--ref-audio", required=True, help="Path to reference voice WAV (5-10s)")
    parser.add_argument("--model-path", required=True, help="Path to Qwen3TTS model snapshot directory")
    parser.add_argument("--output-dir", default="tts", help="Output directory (default: tts)")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda", "mps"], help="Device (default: cpu)")
    parser.add_argument("--sample-rate", type=int, default=24000, help="Output sample rate (default: 24000)")
    parser.add_argument(
        "--paragraph-mode",
        action="store_true",
        help="Merge sentences into paragraphs for more natural prosody (recommended). "
             "Uses merge_to_paragraphs() to group sentences, generates each paragraph as "
             "one continuous TTS call, and crossfades paragraph boundaries.",
    )
    parser.add_argument(
        "--para-target-chars",
        type=int,
        default=60,
        help="Target paragraph size in chars (default: 60)",
    )
    parser.add_argument(
        "--para-max-chars",
        type=int,
        default=120,
        help="Maximum paragraph size in chars (default: 120)",
    )
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    # Read script
    with open(args.script, "r", encoding="utf-8") as f:
        full_text = f.read().strip()

    print(f"Script: {len(full_text)} chars")

    segments = split_sentences(full_text)
    print(f"Sentences: {len(segments)}")

    # Determine generation units: individual sentences or merged paragraphs
    if args.paragraph_mode:
        para_groups = merge_to_paragraphs(
            segments,
            target_chars=args.para_target_chars,
            max_chars=args.para_max_chars,
        )
        # Build paragraph texts
        para_texts = ["".join(segments[i] for i in group) for group in para_groups]
        # Also keep sentence-level info for SRT
        para_sentences = [[segments[i] for i in group] for group in para_groups]
        generation_units = para_texts
        use_paragraph_mode = True
        print(f"Paragraphs: {len(para_groups)}")
        for pi, (pt, ps) in enumerate(zip(para_texts, para_sentences)):
            print(f"  [{pi}] {len(pt)} chars, {len(ps)} sentences: {pt[:60]}...")
    else:
        generation_units = segments
        use_paragraph_mode = False

    # Load model
    print(f"\nLoading model from: {args.model_path}")
    print(f"Device: {args.device}")
    model = Qwen3TTSModel.from_pretrained(
        args.model_path,
        device_map=args.device,
        dtype=torch.float32,
        local_files_only=True,
    )
    print("Model loaded!")

    # Create voice clone prompt
    print("\nCreating voice clone prompt...")
    prompt_items = model.create_voice_clone_prompt(
        ref_audio=args.ref_audio,
        x_vector_only_mode=True,
    )
    print(f"Prompt items: {len(prompt_items)}")

    # Generate each unit (sentence or paragraph)
    all_audio = []
    durations = []
    unit_files = []

    for i, text in enumerate(generation_units):
        fname = os.path.join(args.output_dir, f"unit_{i:03d}.wav")
        unit_files.append(fname)

        preview = text[:60] + ("..." if len(text) > 60 else "")
        print(f"[{i+1}/{len(generation_units)}] {preview}", end=" ", flush=True)

        try:
            wavs, sr = model.generate_voice_clone(
                text=text,
                language="Chinese",
                voice_clone_prompt=prompt_items,
                non_streaming_mode=True,
            )
            audio = wavs[0]
            sf.write(fname, audio, sr)
            all_audio.append(audio)
            dur = len(audio) / sr
            durations.append(dur)
            print(f"OK ({dur:.1f}s)")
        except Exception as e:
            print(f"ERROR: {e}")
            durations.append(0)

    # Generate SRT
    srt_path = os.path.join(args.output_dir, "subtitles.srt")
    print(f"\nGenerating SRT: {srt_path}")

    with open(srt_path, "w", encoding="utf-8") as f:
        if use_paragraph_mode:
            # Paragraph mode: distribute time within each paragraph proportionally
            # by character count. Add gaps between paragraphs.
            current_ms = 0
            para_gap_ms = 400  # gap between paragraphs
            entry_idx = 1
            para_durations = durations  # duration of each paragraph

            for pi, (para_dur, sentences) in enumerate(zip(para_durations, para_sentences)):
                if para_dur == 0:
                    continue

                # Gap between paragraphs (except first)
                if pi > 0:
                    current_ms += para_gap_ms

                para_start_ms = current_ms
                para_end_ms = current_ms + int(para_dur * 1000)

                total_chars = sum(len(s) for s in sentences)
                if total_chars == 0:
                    continue

                # Distribute duration by character count
                char_cumulative = 0
                for si, sent in enumerate(sentences):
                    sent_start_frac = char_cumulative / total_chars
                    char_cumulative += len(sent)
                    sent_end_frac = char_cumulative / total_chars

                    sent_start_ms = int(para_start_ms + sent_start_frac * para_dur * 1000)
                    sent_end_ms = int(para_start_ms + sent_end_frac * para_dur * 1000)

                    # Small gap within paragraph (60ms)
                    if si < len(sentences) - 1:
                        sent_end_ms = max(sent_start_ms + 100, sent_end_ms - 60)

                    f.write(f"{entry_idx}\n")
                    f.write(f"{format_srt_time(sent_start_ms)} --> {format_srt_time(sent_end_ms)}\n")
                    f.write(f"{sent}\n\n")
                    entry_idx += 1

                current_ms = para_end_ms
        else:
            # Sentence mode: simple sequential (original behavior)
            current_ms = 0
            for i, (dur, text) in enumerate(zip(durations, segments)):
                if dur == 0:
                    continue
                start_ms = current_ms
                end_ms = current_ms + int(dur * 1000)
                current_ms = end_ms + 50  # 50ms gap

                f.write(f"{i+1}\n")
                f.write(f"{format_srt_time(start_ms)} --> {format_srt_time(end_ms)}\n")
                f.write(f"{text}\n\n")

    # Concatenate full audio with crossfade in paragraph mode
    if all_audio:
        if use_paragraph_mode:
            # Crossfade between paragraphs to prevent clicks
            fade_samples = int(0.03 * args.sample_rate)  # 30ms
            gap_samples = int(0.5 * args.sample_rate)     # 500ms between paragraphs
            fade_in = np.linspace(0, 1, fade_samples, dtype=np.float32)
            fade_out = np.linspace(1, 0, fade_samples, dtype=np.float32)

            parts = []
            for i, audio in enumerate(all_audio):
                audio = audio.astype(np.float32)
                # Add gap between paragraphs (except first)
                if i > 0:
                    parts.append(np.zeros(gap_samples, dtype=np.float32))
                # Crossfade start of paragraph (except first)
                if i > 0 and len(audio) > fade_samples * 2:
                    audio[:fade_samples] *= fade_in
                # Crossfade end of paragraph (except last)
                if i < len(all_audio) - 1 and len(audio) > fade_samples * 2:
                    audio[-fade_samples:] *= fade_out[-len(audio[-fade_samples:]):]
                parts.append(audio)

            full = np.concatenate(parts)
        else:
            full = np.concatenate(all_audio)

        total_dur = len(full) / args.sample_rate
        full_path = os.path.join(args.output_dir, "full_audio.wav")
        sf.write(full_path, full, args.sample_rate)

        print(f"\n=== Done ===")
        print(f"Full audio: {full_path} ({total_dur:.1f}s)")
        print(f"SRT: {srt_path}")
        mode_label = "paragraphs" if use_paragraph_mode else "sentences"
        print(f"Units ({mode_label}): {len(unit_files)} files")
    else:
        print("\nERROR: No audio generated!")
        sys.exit(1)


if __name__ == "__main__":
    main()