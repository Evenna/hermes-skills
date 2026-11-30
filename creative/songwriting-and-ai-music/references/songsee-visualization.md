# songsee — Audio Spectrogram & Feature Visualization

CLI tool to generate spectrograms and multi-panel audio feature visualizations from audio files.

Repo: https://github.com/steipete/songsee

## Install

Requires Go:
```bash
go install github.com/steipete/songsee/cmd/songsee@latest
```
Optional: `ffmpeg` for formats beyond WAV/MP3.

## Quick Start

```bash
# Basic spectrogram
songsee track.mp3

# Save to specific file
songsee track.mp3 -o spectrogram.png

# Multi-panel grid
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux

# Time slice
songsee track.mp3 --start 12.5 --duration 8 -o slice.jpg

# From stdin
cat track.mp3 | songsee - --format png -o out.png
```

## Visualization Types (`--viz`)

| Type | Description |
|------|-------------|
| `spectrogram` | Standard frequency spectrogram |
| `mel` | Mel-scaled spectrogram |
| `chroma` | Pitch class distribution |
| `hpss` | Harmonic/percussive separation |
| `selfsim` | Self-similarity matrix |
| `loudness` | Loudness over time |
| `tempogram` | Tempo estimation |
| `mfcc` | Mel-frequency cepstral coefficients |
| `flux` | Spectral flux (onset detection) |

Multiple types render as a grid in a single image.

## Flags

| Flag | Description |
|------|-------------|
| `--viz` | Comma-separated visualization types |
| `--style` | Color palette: `classic`, `magma`, `inferno`, `viridis`, `gray` |
| `--width` / `--height` | Output dimensions |
| `--window` / `--hop` | FFT window and hop size |
| `--min-freq` / `--max-freq` | Frequency range filter |
| `--start` / `--duration` | Time slice |
| `--format` | `jpg` or `png` |
| `-o` | Output file path |

## Notes
- WAV and MP3 decoded natively; other formats need `ffmpeg`
- Output images can be analyzed with `vision_analyze` for automated audio analysis
- Useful for comparing AI music outputs, debugging synthesis pipelines
