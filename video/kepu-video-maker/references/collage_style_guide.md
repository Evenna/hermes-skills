# Collage B-roll Style Guide

This guide defines the editorial halftone paper-collage visual style for kepu video B-roll images.
Integrated from the `gbro-collage-broll` skill.

## Design Language

### Core Principles

1. **One metaphor per image** — compress the segment's core idea into a single visual metaphor
2. **Flat color field background** — solid, bold, uniform color; no gradients, no patterns (except paper grain)
3. **Halftone cut-outs** — main subjects are black-and-white photographic elements with visible printed dot pattern
4. **Colored cardstock accents** — 1-2 accent colors max, used for information hierarchy (e.g., a red card = warning, yellow card = tool)
5. **3-6 key objects** — not more; too many objects weaken the metaphor and destabilize generation
6. **No text** — zero typography, zero numerals, zero logos, zero UI elements

### Texture & Material

| Element | Specification |
|---------|--------------|
| Background | Flat color field with fine uncoated-paper fiber grain |
| Halftone dots | Visible printed dot pattern on B&W cut-outs |
| Cut edges | Crisp, machine-cut (not torn, not scalloped) |
| Keylines | Thin warm-cream (#F5E6D3) border around each paper piece |
| Shadows | Soft, low-opacity (20-30%), physical drop shadow |
| Overall | Stop-motion paper craft aesthetic, NOT glossy, NOT 3D |

## Color Semantics

Choose the background color based on what the segment is about:

```
焦橙 #D2691E  →  time pressure, labor, urgency, countdown
芥末黄 #D4A017 →  tools, warning, experience, friction
墨绿 #2D5016  →  cognition, learning, system reset, insight
深紫 #4B0082  →  standards, memory, accumulation, long-term
青绿 #008080  →  collaboration, automation, execution, flow
钴蓝 #0047AB  →  AI, tech, intelligence, data (use sparingly)
奶油白 #F5E6D3 →  clean slate, new beginning, contrast, calm
暗红 #8B0000  →  failure, risk, danger, limitation
```

**Rule**: Same design language across all segments, but different background colors based on content.

## Metaphor Design Process

### Step 1: Extract

From the script segment, extract:
- **Core meaning**: what should the viewer understand?
- **Emotion**: calm, surprised, urgent, enlightened, absurd, ironic
- **Action verb**: open, connect, leak, bind, archive, ignite, compress, fork, assemble
- **Visual metaphor**: machine, clock, film strip, filing cabinet, console, rulebook, funnel, track, chess piece

### Step 2: Compress

Reduce to 3-6 key objects. Example:

```
Script: "Google's new robot brain can understand what it sees and plan actions"
Metaphor: A brain-shaped puzzle being assembled from paper pieces on a teal field
Objects: (1) brain outline (2) puzzle piece 1 - eye/camera (3) puzzle piece 2 - gear (4) puzzle piece 3 - hand
Color: teal #008080 (automation/intelligence)
```

### Step 3: Write Prompt

Use the prompt template from SKILL.md Stage 3.

## Diagram Compatibility

When a segment needs a data chart or architecture diagram:

1. Use the **same background color** as the adjacent collage segments
2. Use **simple geometric shapes** (rectangles, circles, arrows) cut from "paper"
3. Apply the **same cream keylines and soft shadows**
4. **No grid lines, no axis labels** — use visual proportion only
5. Generate with Python (matplotlib/Pillow) matching the palette

Example: A bar chart comparing success rates should use colored cardstock bars on a flat color field, with no axis text — just relative bar heights.

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Too many objects | Reduce to 3-6 max; split into two segments if needed |
| Text in image | Regenerate; add "no typography" to prompt |
| Photorealistic | Add "editorial paper collage, stop-motion craft" |
| Glossy/3D | Add "flat 2D paper craft, no glossy 3D" |
| Cluttered background | Increase negative space; central subject in middle 70% |
| Inconsistent style | Use exact same style phrases across all prompts |
| Blue everywhere | Vary background colors by content semantics |
