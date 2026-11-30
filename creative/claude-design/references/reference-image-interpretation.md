# Reference Image Interpretation

When a user sends an image alongside a creative/design request, the image almost always shows **what they want** (the target), not the current broken state.

## The #1 Pitfall: Confusing Reference Intent

> **User sends image → agent analyzes it → agent concludes "this is X" → agent changes code AWAY from X**

**The Rule:**
> **A reference image shows the TARGET, not the problem.**
> When a user says "像这样" / "用这个形式" / "参考这张图", they mean: **make it match this image**.
> Do NOT interpret the reference as "current broken state to fix away from".

If genuinely ambiguous, ask one short question:
> "这张图是你希望实现的效果，还是有问题的现状？"

## How to Analyze an Image File

**Method 1: PIL pixel analysis (fast, always works)**
```python
from PIL import Image
import numpy as np

img = Image.open('/path/to/image.webp')
arr = np.array(img.convert('RGB'))
r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]

print(f'R mean:{r.mean():.1f} max:{r.max()}')
print(f'G mean:{g.mean():.1f} max:{g.max()}')
print(f'B mean:{b.mean():.1f} max:{b.max()}')

print('Red-dominant:', np.sum((r>150) & (r>g*1.5) & (r>b*1.5)))
print('Green-dominant:', np.sum((g>150) & (g>r*1.5) & (g>b*1.5)))
print('Blue-dominant:', np.sum((b>150) & (b>r*1.5) & (b>g*1.5)))
print('Grayscale (R≈G≈B):', np.sum(np.abs(r.astype(int)-g.astype(int))<15))
```

**Method 2: ASCII art map (understand layout)**
```python
H, W = arr.shape[:2]
scale_y, scale_x = max(1, H//46), max(1, W//82)
for r_idx in range(46):
    row = ''
    for c_idx in range(82):
        region = arr[r_idx*scale_y:(r_idx+1)*scale_y, c_idx*scale_x:(c_idx+1)*scale_x]
        avg = region.mean()
        row += '#' if avg>80 else '+' if avg>40 else '.' if avg>20 else ' '
    print(f'{r_idx:2d}|{row}|')
```

ASCII map reveals: `###` clusters = dense bright content; vertical columns of dots = Matrix-style rain; scattered dots at top/bottom with dense center = particle sphere + HUD.

**Method 3: delegate_task vision** — only if PIL analysis is inconclusive. WARNING: vision subagent can time out (600s) on this server.

## Interpretation Protocol

1. **Run PIL analysis first** — fast, reliable, gives exact color channel data
2. **Generate ASCII map** — reveals structural layout without rendering
3. **State your reading explicitly before acting**: e.g., "图里是深黑背景 + 纯绿色竖列字符雨。我理解你要把数字流改成这种样式，对吗？"
4. **Wait for confirmation if any ambiguity** — 1 sentence, direct
5. **Then act**

## Common Reference Image Types

| What PIL shows | Likely intent |
|---|---|
| Single dominant channel (G only, pure green) | "Make the effect this color scheme" |
| Grayscale (R≈G≈B) with dark background | UI screenshot — match this layout/style |
| Mixed colors, structured layout | UI design reference — replicate the design |
| Dense vertical column patterns | Animation style reference (Matrix rain, etc.) |
| Two poles sparse, equator dense scatter | Particle sphere distribution reference |

## Glassmorphism / Translucency: Sample, Don't Assume

**Two failure modes, not one — glass has a sweet spot in the MIDDLE.** There are two ways to get glass wrong, and Evenna hit both on the TIDAL RECIPE site in the SAME task:
- **Too opaque** = a frosted white panel (heavy blur, `rgba(255,255,255,.10+)` bg, big shadow) that reads as an AI-slop card and buries the background.
- **Too transparent** = near-invisible glass (`.04` bg, `blur(6px)`, no shadow, hairline border) that has "no 质感 / 看不出玻璃效果" — the user literally said 「你的玻璃效果还是看不出来，晶莹剔透的感觉呢」.

The target Evenna actually wanted is **晶莹剔透 (crystalline / like real cut glass)** — which is NOT achieved by a single opacity value at all. It's achieved by **layered optical detail** that simulates how light hits real glass. Do NOT reach for either extreme; build the crystalline recipe below.

**Diagnose the real values by pixel-sampling regions**, don't eyeball:
```python
from PIL import Image
img = Image.open('/path/ref.png').convert('RGB'); W,H = img.size; px = img.load()
def reg(x0,y0,x1,y1):
    r=g=b=n=0
    for x in range(x0,x1,4):
        for y in range(y0,y1,4):
            p=px[x,y]; r+=p[0]; g+=p[1]; b+=p[2]; n+=1
    return (r//n,g//n,b//n)
# Sample the CARD region vs surrounding BACKGROUND at the same height.
print('card ', reg(620,300,1040,760))
print('bg   ', reg(60,300,480,760))
```
- If card ≈ background (same hue/brightness, e.g. both teal ocean) → the glass is **near-transparent**. There is no opaque panel. Use `background:rgba(255,255,255,.04)`, `backdrop-filter:blur(6px)`, `border:1px solid rgba(255,255,255,.16)`, **no box-shadow**.
- If a rectangular block is clearly brighter/whiter than its surroundings → it's a real frosted panel; heavier blur + higher white opacity is correct.
- **Also scan a horizontal brightness profile** (`[sum(px[x,y])//3 for x in range(...)]` across several rows) to confirm whether the bright pixels form a *rectangular panel* or are just a **giant ghost watermark text** catching light. Watermark ≠ panel — don't build a card where there's only big translucent type on the photo.

**The 晶莹剔透 (crystalline glass) recipe — 5 layered optical cues.** A single `rgba` fill never looks like glass. Real cut-glass / iOS-frosted-crystal needs these stacked. This is the version Evenna approved:
```css
.glass{
  position:relative; overflow:hidden;
  /* 1. glossy diagonal gradient body — light hits top-left, darkens to bottom-right */
  background:linear-gradient(135deg, rgba(255,255,255,.28) 0%, rgba(255,255,255,.06) 32%,
                                     rgba(255,255,255,.02) 60%, rgba(255,255,255,.10) 100%);
  /* 2. stronger, saturated, BRIGHTENED blur — refracts+enriches the bg through the glass */
  backdrop-filter:blur(16px) saturate(1.7) brightness(1.08);
  -webkit-backdrop-filter:blur(16px) saturate(1.7) brightness(1.08);
  border:1px solid rgba(255,255,255,.35);
  border-radius:22px;
  /* 3. drop shadow LIFTS the card off the background (float), + inset highlights = glass "thickness" */
  box-shadow:0 24px 60px rgba(0,0,0,.30),
             inset 0 1px 1px rgba(255,255,255,.6),
             inset 0 -1px 1px rgba(255,255,255,.12);
}
/* 4. top sheen band — the reflection of a light source on the glass face */
.glass::before{ content:""; position:absolute; top:0; left:0; right:0; height:55%;
  background:linear-gradient(180deg, rgba(255,255,255,.22), rgba(255,255,255,0));
  pointer-events:none; border-radius:22px 22px 0 0; }
/* 5. corner specular highlight — the bright "hot spot" of cut crystal */
.glass::after{ content:""; position:absolute; top:-40%; left:-10%; width:60%; height:80%;
  background:radial-gradient(ellipse at center, rgba(255,255,255,.35), rgba(255,255,255,0) 70%);
  transform:rotate(-18deg); pointer-events:none; }
.glass > *{ position:relative; z-index:1; } /* keep content above the ::before/::after layers */
```
Mnemonic for what makes it read as crystal: **gradient body + saturated bright blur + top sheen + corner specular + inset edge highlights + drop shadow to float it.** Transparency alone is NOT enough — those 5 light cues are the "晶莹剔透".

 `text-shadow:0 1px 8px–12px rgba(0,0,0,.5)` to stay legible over a photo — the reference does this. Bump internal divider borders to `rgba(255,255,255,.28)` so they don't vanish.

This also reconciles with the SKILL.md anti-slop rule "no glassmorphism by default": when a reference *does* call for glass, make it the restrained near-transparent kind, not the AI-slop frosted-white card.

## Pitfalls

1. **Reference = target, not problem** — the most common mistake.
6. **"玻璃效果不对" is a two-sided error — don't just crank transparency.** Evenna's full arc on the TIDAL RECIPE site (Sept 2026): I first built a frosted panel (`.10` + `blur(22px)` + big shadow) → too opaque; I overcorrected to near-invisible (`.04` + `blur(6px)` + no shadow) → she said 「玻璃效果还是看不出来，晶莹剔透的感觉呢」. Neither extreme is "glass." The fix is NOT "more transparent" — it's the **5-cue crystalline recipe above** (gradient body + saturated bright blur + top sheen + corner specular + inset edge highlights + drop shadow). When she says glass is wrong, reach for that recipe, not for a single opacity tweak.
2. **PIL vs delegate_task vision**: PIL is always available and fast. `delegate_task` with vision tools can time out (600s). Prefer PIL + execute_code.
3. **WebP files**: PIL reads them natively. No conversion needed.
4. **"All black" false negative**: A mostly-black image will have average pixel values near zero. Don't conclude "image is empty" — check `max` values and non-zero pixel count.
5. **User feedback style (Evenna)**: She will say "你有没有识图能力" not explain what went wrong. Re-analyze the image and explicitly state your interpretation before proceeding.

## See Also
- `references/pixel-analysis-patterns.md` — pixel analysis pattern library
