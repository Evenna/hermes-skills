# Premium Dark Glass UI — Condensed Research Reference
*Sources: Apple HIG 2024, WWDC 2024, Motionographer, Codrops, Smashing Magazine, CSS-Tricks, School of Motion, Dribbble, Behance*

---

## The 10 Principles That Make Glass Feel Premium (Not Tutorial)

1. **Restraint = luxury** — 80% white / 15% gray / 5% accent. One accent color per UI.
2. **Noise texture = tactility** — SVG fractalNoise at 3.5–5% opacity + mix-blend-mode: overlay. Without it = web demo. With it = Apple quality.
3. **Consistent light source** — always upper-left. Use `linear-gradient(135deg, rgba(255,255,255,0.085), rgba(255,255,255,0.03))`.
4. **Asymmetric animation** — slow enter (0.5–0.6s), fast exit (0.3s). Cinematic feel.
5. **Weight contrast typography** — heavy metric value (800) + light unit/label (300–400). Creates visual hierarchy.
6. **Always include saturate()** — `backdrop-filter: blur(40px) saturate(200%)`. The saturation is what makes iOS glass different from regular blur.
7. **Color temperature signals mood** — cool (#0A84FF blue) = precision/tech; warm (amber) = human/emotional.
8. **Hairline borders** — 0.5px, not 1–2px. Thinner = more refined.
9. **Inset highlight** — `inset 0 1px 0 rgba(255,255,255,0.15)` simulates top-edge specular light.
10. **Negative letter-spacing at large sizes** — -0.04em at 72px+, -0.02em at 24px+. Tighter = more premium.

---

## iOS Material System (CSS Equivalents)

| iOS Material | backdrop-filter | background |
|---|---|---|
| ultraThinMaterial dark | blur(20px) saturate(180%) | rgba(28,28,30,0.55) |
| thinMaterial dark | blur(40px) saturate(200%) | rgba(28,28,30,0.65) |
| regularMaterial dark | blur(40px) saturate(180%) | rgba(28,28,30,0.75) |
| thickMaterial dark | blur(40px) | rgba(44,44,46,0.85) |

For overlays on pure black video: use the directional gradient approach (see main SKILL.md) rather than these system colors.

---

## Apple Typography System (for UI Overlays)

```css
/* Category header (e.g., "EVANS · 正在协调") */
font-size: 10px; letter-spacing: 0.16em; text-transform: uppercase; color: rgba(245,245,247,0.3);

/* Hero metric (e.g., "23 g") */
font-size: 48–72px; font-weight: 800; letter-spacing: -0.04em; color: rgba(245,245,247,0.95);

/* Unit/label below metric */
font-size: 18–24px; font-weight: 300; color: rgba(245,245,247,0.5);

/* Standard body */
font-size: 13–14px; font-weight: 400; letter-spacing: -0.01em; line-height: 1.5;

/* Tabular numbers for timers/counters */
font-variant-numeric: tabular-nums;
```

Apple uses `rgba(245,245,247,*)` not `#FFFFFF` — near-white avoids harshness on OLED.

---

## Cinematic Lower-Third / Character Card Patterns

### Apple TV+ Style (no backing plate — text floats)
- Pure white text on dark video area — NO glass card backing
- Name: 18–20px, weight 600
- Role/description: 13px, weight 300, letter-spacing 0.06em, 50% opacity
- Animation: line draws left→right (scaleX) → name clips in (clip-path) → subtitle fades up
- Entry: 0.4–0.5s. Hold: 3–4s. Exit: 0.3s (asymmetric).
- Position: 10–15% from bottom, 5–8% from left

### Netflix Documentary Style
- Gradient backing plate: `linear-gradient(90deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 100%)`
- Name in Bold, role in Light with 0.08–0.12em letter-spacing
- Horizontal rule (1px white) between name and role

### Animation Sequence (documentary standard)
```
0ms:    horizontal rule draws in (scaleX 0→1, 0.4s)
+150ms: name clips in (clip-path: inset(0 100% 0 0) → inset(0 0% 0 0), 0.5s, cubic-bezier(0.77,0,0.175,1))
+300ms: subtitle fades up (translateY 8px + opacity, 0.55s)
+450ms: tertiary line fades up
Hold 4s...
Exit:   all fade 0.3s ease-in
```

---

## Apple Keynote Product Spec Overlay Pattern

```
Category label: 10px, ALL-CAPS, letter-spacing 0.16em, 25% opacity
Hero value:     48–72px, weight 800, letter-spacing -0.04em, 95% opacity
Unit:           24–28px, weight 300, 50% opacity (inline after value)
```

Number count-up: JS animation with `easeOutExpo` timing. Each spec item appears at 0.25s intervals (translateY 20px + opacity).

Grid: 2×3 or 3×2 with equal spacing. Float text directly on black (no outer glass card).

---

## CSS Recipes

### Complete Glass Card
```css
.glass-card {
  background: linear-gradient(135deg, rgba(255,255,255,0.085) 0%, rgba(255,255,255,0.03) 100%);
  backdrop-filter: blur(40px) saturate(200%);
  -webkit-backdrop-filter: blur(40px) saturate(200%);
  border: 0.5px solid rgba(255,255,255,0.12);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.15);
  position: relative; overflow: hidden;
}
.glass-card::after {
  content: '';
  position: absolute; inset: 0;
  border-radius: inherit;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  opacity: 0.035; mix-blend-mode: overlay; pointer-events: none;
}
```

### iOS-style Glass Button
```css
.glass-btn {
  background: rgba(255,255,255,0.1);
  backdrop-filter: blur(40px) saturate(200%);
  border: 0.5px solid rgba(255,255,255,0.15);
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.12);
  color: rgba(245,245,247,0.9);
  font: 600 15px/1 -apple-system, sans-serif;
  letter-spacing: -0.01em;
}
```

### Incoming Call Banner (slide-down pill)
```css
.call-banner {
  position: fixed; top: 20px; left: 50%; transform: translateX(-50%);
  width: 320px;
  /* glass card styles above */
  box-shadow: 0 8px 32px rgba(0,0,0,0.5), 0 0 30px rgba(255,159,10,0.12), inset 0 1px 0 rgba(255,255,255,0.15);
  animation: slideDown 0.5s cubic-bezier(0.34,1.56,0.64,1) forwards;
}
@keyframes slideDown {
  from { transform: translateX(-50%) translateY(-80px); opacity: 0; }
  to   { transform: translateX(-50%) translateY(0);    opacity: 1; }
}
```

### Clip-path Text Reveal (Apple TV+ style)
```css
.reveal-text {
  clip-path: inset(0 100% 0 0);
  animation: textReveal 0.5s cubic-bezier(0.77,0,0.175,1) forwards;
}
@keyframes textReveal {
  to { clip-path: inset(0 0% 0 0); }
}
```

### Organic Waveform (32 bars, audio viz)
```js
// See scripts/record_ui.js for full implementation
// Key: each bar has independent phase offset + speed for organic (non-robotic) feel
const bars = Array.from({length: 32}, (_, i) => ({
  phase: Math.random() * Math.PI * 2,
  speed: 0.8 + Math.random() * 0.8,
  maxH: 6 + 42 * Math.exp(-0.5 * ((i - 15.5) / 5.5) ** 2)  // gaussian envelope
}));
```

---

## Easing Reference

| Name | CSS cubic-bezier | Use case |
|---|---|---|
| easeOutExpo | cubic-bezier(0.19, 1, 0.22, 1) | Standard settle, elements dropping into place |
| Spring overshoot | cubic-bezier(0.34, 1.56, 0.64, 1) | Bouncy popups, pill banners |
| Filmic wipe | cubic-bezier(0.77, 0, 0.175, 1) | Text clip-path reveal |
| Apple standard | cubic-bezier(0.25, 0.1, 0.25, 1) | iOS system animations |
| Cinematic snappy | cubic-bezier(0.25, 0.46, 0.45, 0.94) | Quick transitions |
