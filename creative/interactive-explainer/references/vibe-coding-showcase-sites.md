# Vibe Coding Showcase Sites — Confirmed Embeddable

Verified June 2026. Run `curl -sIL --max-time 5 <url>` and check for `X-Frame-Options` before use.

## ✅ Confirmed iframe-embeddable

| Site | URL | Why It's Impressive | Notes |
|------|-----|---------------------|-------|
| Bruno Simon Portfolio | https://bruno-simon.com | Toy-car WebGL portfolio, drive to navigate projects. Awwwards SOTD, 10M+ views. Three.js + Cannon.js physics, achievements, multiplayer | Arrow keys / WASD to drive |
| Project Aperture | https://www.project-aperture.com | Europe travel photography as cinematic WebGL — scattered photo grids, motion blur reveals, cursor viewfinder. Awwwards Nominee 9.9/10, June 2026 | Three.js + GSAP + Nuxt |
| Nithin Warrier | https://www.nithinmwarrier.com | Explicitly "brought to life with Claude Code" — Awwwards Nominee June 2026. First AI-coded sites to reach Awwwards | Three.js canvas hero |
| IZANAMI | https://izanami-official.com | Japanese wellness brand, silk-like WebGL fluid sim, deep parallax, ritual-like nav animations. "Digital tea ceremony" | WebGL + GSAP |
| Spotify Wrapped Party | https://wrapped-party.activetheory.dev | Multiplayer Spotify Wrapped — up to 9 friends, cinematic WebGL transitions, real-time leaderboards. Active Theory studio | WebGL + GSAP + Firebase |
| Lacoste Polo Factory | https://members-play.lacoste.com/polo-factory-experience/ | Immersive 3D factory tour — dye machines, embroidery machines, all WebGL. Awwwards Nominee. Merci Michel studio | Three.js, gamified |
| Elva Labs | https://elvalabs.ai | AI video editor site. Black/white glass-blob UI, 30+ behavioral states, WebGL transitions. Awwwards SOTD + DEV Award June 2026 | Lazarev. Agency |
| fly.pieter.com | https://fly.pieter.com | Browser flight sim, multiplayer, ATC, weather, terrain — all vibe-coded with Cursor+Claude in hours. 1M+ impressions | Three.js; use `sandbox="allow-scripts allow-same-origin allow-forms allow-popups"` |

## ❌ Not embeddable (X-Frame-Options blocks)

| Site | URL | Block Reason | Alternative |
|------|-----|--------------|-------------|
| neal.fun (all subpages) | https://neal.fun/* | `X-Frame-Options: SAMEORIGIN` (Cloudflare) | Show link-out card; can screenshot for static slide |
| GitHub (any page) | https://github.com/* | `X-Frame-Options: deny` + CSP `frame-ancestors 'none'` | Show repo screenshot or link-out card |
| Teachable Machine | https://teachablemachine.withgoogle.com | `X-Frame-Options: SAMEORIGIN` | Link-out only |
| ai.grand.prix | https://ai.grand.prix | DNS issues (may be down) | Link-out card with screenshot |

## Slide Structure (proven)

Left info panel (380px):
- Category eyebrow (JetBrains Mono, 9px, colored)
- Award badge if applicable (`background: rgba(255,159,10,.1); border: 1px solid rgba(255,159,10,.25); color: #FF9F0A`)
- `<h2>` title, 2-line, tight tracking
- Author line (JetBrains Mono 10px, muted)
- 2-paragraph description with `<strong>` highlights
- Tech tags (pills, `rgba(255,255,255,.05)` bg)
- External link button

Right demo panel (`flex: 1`):
- `<iframe>` 100% width/height, `border: none`
- `demo-tag` badge (top-right, blurred dark bg)
- `demo-src` label (bottom-left, very muted)

## Context

These were sourced/verified for Evenna's Vibe Coding courseware (June 2026, `/root/evans-home/vibe/`).
The user's explicit requirement: "real finished products, high art quality, beautiful" — not technical demos or code snippets.
