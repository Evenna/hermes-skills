#!/usr/bin/env python3
"""Split SRT subtitles into sentence-level entries.

Mandatory step after TTS generation: segments contain long text blocks that
display too much text at once. This script splits each segment's text into
individual sentences, allocating time proportionally by character count.

Usage:
    python3 split_sentences.py <input.srt> <output.srt>

Algorithm:
    - Split Chinese text on 。！？：， punctuation
    - Merge very short fragments (<3 chars) with previous sentence
    - Allocate time proportionally: sentence_duration = segment_duration * (len(sentence) / total_chars)
    - Minimum 0.8s per sentence
    - Clamp to segment boundary
"""
import re
import sys


def parse_time(t):
    """Parse SRT timestamp to seconds."""
    h, m, s = t.split(":")
    s, ms = s.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def fmt_time(sec):
    """Format seconds to SRT timestamp."""
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int((sec - int(sec)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def split_text(text):
    """Split Chinese text into sentences, preserving punctuation."""
    parts = re.split(r'(?<=[。！？：，])', text)
    parts = [p.strip() for p in parts if p.strip()]
    # Merge very short fragments
    merged = []
    for p in parts:
        if merged and len(p) <= 3:
            merged[-1] += p
        elif merged and len(merged[-1]) <= 5:
            merged[-1] += p
        else:
            merged.append(p)
    return merged


def split_srt(input_path, output_path):
    """Read SRT, split each entry into sentences, write new SRT."""
    with open(input_path, "r", encoding="utf-8") as f:
        content = f.read()

    blocks = re.split(r'\n\n+', content.strip())
    entries = []
    for block in blocks:
        lines = block.strip().split("\n")
        if len(lines) < 3:
            continue
        idx = int(lines[0])
        times = lines[1]
        text = " ".join(lines[2:])
        match = re.match(r'(\S+)\s*-->\s*(\S+)', times)
        if not match:
            continue
        start = parse_time(match.group(1))
        end = parse_time(match.group(2))
        entries.append({"idx": idx, "start": start, "end": end, "text": text})

    new_entries = []
    counter = 1
    for entry in entries:
        sentences = split_text(entry["text"])
        total_dur = entry["end"] - entry["start"]
        total_chars = sum(len(s) for s in sentences)

        if total_chars == 0:
            continue

        current_time = entry["start"]
        for sent in sentences:
            ratio = len(sent) / total_chars
            dur = total_dur * ratio
            dur = max(dur, 0.8)  # minimum 0.8s
            sent_end = current_time + dur

            if sent_end > entry["end"]:
                sent_end = entry["end"]

            new_entries.append({
                "idx": counter,
                "start": current_time,
                "end": sent_end,
                "text": sent,
            })
            counter += 1
            current_time = sent_end

    with open(output_path, "w", encoding="utf-8") as f:
        for i, e in enumerate(new_entries):
            if i > 0:
                f.write("\n")
            f.write(f"{e['idx']}\n")
            f.write(f"{fmt_time(e['start'])} --> {fmt_time(e['end'])}\n")
            f.write(f"{e['text']}\n")

    print(f"Split {len(entries)} entries into {len(new_entries)} sentence-level entries.")
    print(f"Saved to: {output_path}")

    for e in new_entries:
        print(f"  {e['idx']:2d} [{fmt_time(e['start'])} -> {fmt_time(e['end'])}] {e['text'][:50]}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input.srt> <output.srt>")
        sys.exit(1)
    split_srt(sys.argv[1], sys.argv[2])