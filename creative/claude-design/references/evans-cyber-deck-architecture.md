# Evans Cyber Dark Web Deck — Architecture Reference

Built June 2026 for Evenna's graduation defense. 17-slide HTML web deck with scroll-snap navigation, deployed to GitHub Pages at `https://evenna.github.io/evans-home/defense/`.

## File Structure

```
defense/
  index.html    — CSS variables, layout shell, nav dots, keyboard handler
  slides.js     — Slides 01–09 as template-literal strings in `slides[]`
  slides2.js    — Slides 10–17 in `slides2[]` + full mount/observer/keyboard logic
```

## Design Tokens

```css
:root {
  --bg:      #07080c;
  --surface: #0d0f15;
  --card:    #111419;
  --border:  rgba(255,255,255,0.06);
  --border2: rgba(255,255,255,0.12);
  --txt:     #eeeef0;
  --txt2:    #6b7280;
  --txt3:    #3a3e47;
  --blue:    #0a84ff;
  --cyan:    #00c7ff;
  --green:   #30d158;
  --orange:  #ff9f0a;
  --purple:  #bf5af2;
  --blue-glow: rgba(10,132,255,0.15);
  --cyan-glow: rgba(0,199,255,0.12);
}
```

Fonts: `Inter Variable` (body/headings) + `JetBrains Mono` (labels, counters, mono data)

## Scroll-Snap Shell (index.html key CSS)

```css
html {
  scroll-snap-type: y mandatory;
  scroll-behavior: smooth;
  overflow-y: scroll;
  height: 100%;
}
.slide {
  width: 100vw; height: 100vh;
  scroll-snap-align: start; scroll-snap-stop: always;
  overflow: hidden; position: relative;
}
```

## Slide Array Pattern (slides.js / slides2.js)

Each file pushes HTML strings into an array:
```js
const slides = [];
slides.push(`<div class="slide" id="s01"> ... </div>`);
// ...
const slides2 = [];
slides2.push(`<div class="slide" id="s10"> ... </div>`);
```

`slides2.js` also contains the full mount function at the bottom.

## Mount + IntersectionObserver (in slides2.js)

```js
(function mount() {
  const all = [...slides, ...slides2];
  const deck = document.getElementById('deck');
  // Insert slides, build nav dots
  all.forEach((html, i) => { ... });

  // Stars canvas
  function drawStars(canvasId) {
    const c = document.getElementById(canvasId);
    c.width = c.parentElement.offsetWidth;
    c.height = c.parentElement.offsetHeight;
    const ctx = c.getContext('2d');
    for (let i = 0; i < 60; i++) { /* small blue/cyan dots */ }
  }
  setTimeout(() => { drawStars('stars01'); drawStars('stars14'); drawStars('stars17'); }, 100);

  // Observer for dot highlight + counter
  const observer = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        const idx = Array.from(deck.children).indexOf(e.target);
        // update dots, counter, localStorage
      }
    });
  }, { threshold: 0.5 });

  // Keyboard nav
  document.addEventListener('keydown', e => {
    // current = slide with getBoundingClientRect().top ≈ 0
    // ArrowDown/Space/PageDown → next; ArrowUp/PageUp → prev
  });
})();
```

## Reusable Components Used

| Class | Purpose |
|---|---|
| `.card` | Glassmorphism base: `rgba(255,255,255,0.025)` bg, `0.5px` border, `blur(20px)` |
| `.card-accent` / `.card-blue` / `.card-cyan` etc. | Colored `border-top: 1.5px` variant |
| `.badge .badge-blue` etc. | Pill labels with color tint background |
| `.chapter-tag` | Mono `JetBrains Mono` uppercase section label with blue left-bar |
| `.stat-num` | Large clamp(36px, 3.6vw, 56px) metric display |
| `.node` | 8×8px circle dot used as bullet/legend indicator |
| `.glow-tl` / `.glow-br` / `.glow-center` | Radial gradient ambient light blobs |
| `.star-canvas` | Absolute-positioned canvas for star particle backgrounds |

## Knowledge Graph (Slide 14)

Inline SVG with:
- `<filter id="glow-blue">` feGaussianBlur for glow effect
- `<line>` edges with varying opacity and `stroke-dasharray` for "candidate" edges
- `<circle>` nodes with layered opacity rings for depth
- Nested `<text>` labels for name + role

## 17-Slide Content Map

| # | Title | Key Visual |
|---|---|---|
| 01 | Cover | EVANS 120px, star canvas, 3 colored nodes |
| 02 | TOC | 2-col grid: outline + time bars |
| 03 | Background | 3 stat cards + 3 defect cards + core question |
| 04 | Theory | 3 theory cards (叙事认同 / 认知卸载 / 得体卸载★) |
| 05 | 6-Layer Architecture | 6-col horizontal cards with numbered circles |
| 06 | Propriety Engine | 3D scoring bars + scene comparison |
| 07 | Persona Evolution | Timeline + 6 trait progress bars |
| 08 | System Form | Pin visual + 4-layer privacy grid |
| 09 | 15 Scenarios | 4-col act summary + S15 special footer |
| 10 | Elderly Scenarios | S02/S04/S05 with score badges |
| 11 | Youth Scenarios | S06/S07/S09/S11 in 2×2 grid |
| 12 | Middle + Philosophy | S12/S13 side-by-side + S15 silence bar |
| 13 | Visual Language | Light semantics table + blue gradient rules |
| 14 | Knowledge Graph | SVG node-link diagram |
| 15 | Contributions | 4 contribution cards (2×2) |
| 16 | Discussion | 2-col: focus/scope left + future directions right |
| 17 | Closing | EVANS 100px, 3 core words, star canvas |

## Deployment

Files live in `/root/evans-home/defense/`. Deploy:
```bash
cp defense/* /root/evans-home/defense/
cd /root/evans-home
git add defense/
git commit -m "Update defense deck"
git push  # token already stored in .git/config
```

URL: `https://evenna.github.io/evans-home/defense/`
