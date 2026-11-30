# Multi-view SPA on GitHub Pages: page hierarchy + full-screen sub-pages

Learned on Dear Socrates (zhinang-tuan, /root/zhinang-tuan). User complaint: "entered a sub-page but the top nav bar is still there — design the hierarchy properly."

## Rule (user preference, applies to all her web apps)
- Level-1 pages (home / cards / themes / stories / login) keep the site nav.
- Any drill-in (story detail, debate hall, live debate, reader) = sub-page: hide the site nav, show a quiet "← Parent" back button top-left (text button, no icon box), optional meta center, Share right.
- Back button + browser Back + Esc all return one level; nav reappears.

## Implementation pattern
- One body class `is-deep`. CSS: `body.is-deep{--site-header-height:0px} body.is-deep .home-hero{display:none!important}`.
- Add it wherever a sub-page opens; REMOVE it in every level-1 entry (`openSitePage`, `showHomePage`, `agoraOnThemes`, the hall-close fn). Missing one removal = nav stuck hidden.
- Detail overlays: `position:fixed;inset:0`, own file (e.g. `assets/story-detail.js` exposing `window.StoryDetail={open,close}`); old module's `open` delegates to it. Push `?story=id` via `history.pushState` when opened from list; `close()` → `history.back()` if pushed else `replaceState` delete param; `popstate` handler hides overlay when param gone. Deep links work without push.
- New asset files must be added to the build script's copy list (`scripts/build_public_preview.py`) and get `?v=` bump in index.html.

## Story-community detail layout (approved 16:9 structure)
- Two columns filling the screen, each scrolls independently: left = byline → question (serif) → tldr → "Where each voice landed" (arch avatar + stance) → gold-border answer → what happened next → ♥ / comment count / "Ask your own" → comment form + list. Right = original conversation: arch avatar + bubble, advisor left, user right (gold-tint bubble), consecutive same speaker collapses avatar/name, system turn = centered rule with label.
- <900px collapse to single column, sticky bar.
- Keep the user's existing list page untouched when she says "use my original" — only replace what she named.

## Verification (puppeteer at 1600×900)
Measure, don't eyeball: home-hero computed display/offsetHeight on list vs detail vs after back; overlay rect = full viewport; column rects; count bubbles; `img.naturalWidth>0` ratio for avatars; pageerror list empty; test list→detail→back, deep link→back, themes→hall→back.

## Gotchas
- Fresh repo clone may lack git identity → set `HOME=/root` on commit too, not only push.
- Built preview swaps `.png` cutouts for `.webp`; JS that builds image paths at runtime must pick the extension itself (preview has `window.ASK_SOCRATES_CATALOG`).
