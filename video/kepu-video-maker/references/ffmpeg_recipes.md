# ffmpeg Recipes for Video Production

## 1. Audio Enhancement (Voice Clarity)

Apply to voiceover audio to remove noise and improve clarity:

```bash
ffmpeg -y -i input.mp3 \
  -af "highpass=f=100,afftdn=nr=15,equalizer=f=2500:t=h:width=2000:g=4,equalizer=f=5000:t=h:width=2000:g=2,bass=g=-3,treble=g=3,acompressor=threshold=-18dB:ratio=2.5:attack=3:release=50" \
  -c:a aac -b:a 192k \
  output-enhanced.mp3
```

Filter chain explanation:
| Filter | Purpose |
|--------|---------|
| `highpass=f=100` | Remove low-frequency rumble below 100Hz |
| `afftdn=nr=15` | FFT-based noise reduction (strength 15) |
| `equalizer=f=2500:g=4` | Boost 2.5kHz for speech presence/clarity |
| `equalizer=f=5000:g=2` | Boost 5kHz for crispness |
| `bass=g=-3` | Reduce bass to remove muddiness |
| `treble=g=3` | Add high-frequency air |
| `acompressor=threshold=-18dB:ratio=2.5` | Gentle compression for consistent levels |

## 2. BGM Mixing

Mix background music with voiceover. **Critical: always start from a clean voiceover-only video.** Never stack BGM on top of an already-mixed video.

### Basic BGM mix (no speed change)

```bash
ffmpeg -y \
  -i voiceover-video.mp4 \
  -stream_loop -1 -i bgm.mp3 \
  -filter_complex "[1:a]volume=0.19,afade=t=in:st=0:d=2,afade=t=out:st=161:d=3[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]" \
  -map 0:v -map "[aout]" \
  -c:v copy \
  -c:a aac -b:a 192k \
  -shortest \
  output.mp4
```

Key parameters:
- `volume=0.19`: BGM at 19% of original volume (adjust 0.15-0.25)
- `stream_loop -1`: Loop BGM if shorter than video
- `normalize=0`: **Essential** — prevents amix from halving voice volume
- `afade`: Fade in at start, fade out before end

## 3. Speed Adjustment

Speed up both video and audio together:

```bash
# 1.5x speed
ffmpeg -y \
  -i input.mp4 \
  -filter_complex "[0:v]setpts=PTS/1.5[vout];[0:a]atempo=1.5[aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 192k \
  output.mp4
```

Calculate new duration: `new_duration = original_duration / speed`

For speeds > 2.0, chain atempo filters: `atempo=2.0,atempo=1.5` for 3.0x.

## 4. Complete Final Mix (All-in-One)

Combine voice enhancement + BGM + speed adjustment in one command:

```bash
SPEED=1.5
BGM_VOLUME=0.19
ORIGINAL_DUR=164.3
NEW_DUR=$(echo "scale=1; $ORIGINAL_DUR / $SPEED" | bc)
FADE_OUT_START=$(echo "scale=1; $NEW_DUR - 2.5" | bc)

ffmpeg -y \
  -i voiceover-video.mp4 \
  -stream_loop -1 -i bgm.mp3 \
  -filter_complex "
    [0:v]setpts=PTS/${SPEED}[vout];
    [0:a]highpass=f=100,afftdn=nr=15,equalizer=f=2500:t=h:width=2000:g=4,equalizer=f=5000:t=h:width=2000:g=2,bass=g=-3,treble=g=3,acompressor=threshold=-18dB:ratio=2.5:attack=3:release=50,atempo=${SPEED}[voice];
    [1:a]volume=${BGM_VOLUME},atempo=${SPEED},afade=t=in:st=0:d=1,afade=t=out:st=${FADE_OUT_START}:d=2[bgm];
    [voice][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]
  " \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 192k \
  -shortest \
  output-final.mp4
```

## 5. Trim Reference Audio for Voice Cloning

```bash
ffmpeg -y -i long-audio.mp3 -t 30 -ac 1 -ar 22000 -b:a 96k reference-30s.mp3
```

## 6. Concatenate TTS Segments

Create a concat list file:
```
file 'seg_001.mp3'
file 'seg_002.mp3'
...
```

Concatenate:
```bash
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy audio.mp3
```

## 7. Static Image to Video (for diagrams)

```bash
ffmpeg -y -loop 1 -i diagram.png \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" \
  -c:v libx264 -t 10 -pix_fmt yuv420p -r 30 \
  diagram-static.mp4
```

## 8. B-roll Trim and Freeze Frame

Trim a clip to exact duration:
```bash
ffmpeg -y -i input.mp4 -vf "trim=duration=13.843,setpts=PTS-STARTPTS" -c:v libx264 -an trimmed.mp4
```

Extend a clip with freeze frame:
```bash
ffmpeg -y -i input.mp4 -vf "tpad=stop_mode=clone:stop_duration=3.8" -c:v libx264 -an extended.mp4
```

## 9. Check Video Specs

```bash
# Duration
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 video.mp4

# All streams
ffprobe -v error -show_entries stream=codec_name,codec_type,sample_rate,channels,width,height -of default video.mp4
```

## Common Pitfalls

1. **Double BGM**: Never mix BGM on top of a video that already has BGM. Always go back to the clean voiceover-only version.

2. **amix normalize**: Without `normalize=0`, amix divides each input by the number of inputs (halving voice volume with 2 inputs).

3. **Subtitle timing after speed change**: Subtitles are burned into the video stream, so `setpts` automatically speeds them up. No separate adjustment needed.

4. **BGM fade timing after speed change**: Recalculate fade-out start time: `fade_out_start = new_duration - fade_out_duration`.

5. **Seedance i2v cropping**: Seedance may output 720x1280 for some images, cropping content. Use static frame conversion for diagrams instead.
