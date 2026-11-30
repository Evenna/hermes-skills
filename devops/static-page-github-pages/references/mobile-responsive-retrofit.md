# Adding phone layout to a finished desktop site ("手机端适配做好一点，电脑端别动")

Use when a site was designed and approved at desktop size and the user asks for it to look right on a phone.
First case: zhinang-tuan (Dear Socrates), 2026-11-28.

Provenance: this note was written after the session's detailed measurement output had been lost to context compaction.
It keeps only what survived in the session summary and the final report. Exact pixel figures are deliberately absent.
Re-measure on the next run; do not treat anything below as a verified fix.

## What the user asked for (Evenna)

- "电脑端现在这个挺好的…不要改变原有的电脑端的排版". The desktop layout is approved. It must not move.
- "不要过多的去改变原有的排版". On the phone, re-flow what exists. Do not redesign.
- She asked whether sites make two versions or one. Answer in one plain sentence before starting:
  one version, the same page re-arranges itself by screen width ("响应式"), so desktop is untouched.

## Method

1. **One extra stylesheet, loaded last, everything inside one media query.**
   - `assets/mobile.css`, whole file wrapped in `@media (max-width: 700px) { … }`.
   - Link it after every other stylesheet (in zhinang-tuan: after `advisor-life.css`).
   - Add it to the build copy list (`scripts/build_public_preview.py`), or it 404s on Pages.
   - Bump `?v=` on all assets.
   - Do not edit the existing desktop rules. The existing stylesheets and `index.html` already hold some
     media queries of their own (e.g. a phone block for the card draw); read them before overriding.
2. **Take the desktop baseline BEFORE writing any CSS.**
   - Record tag, id, class, rect, font-size and position for every element on every page, at 1600×900 and 1280×720.
   - Take it twice. Any difference between two "before" runs is noise, and you need to know it before you compare.
   - Script: `scripts/layout-baseline.js` (`snap` and `diff` modes).
3. **Measure the phone, don't guess.** At 390×844, print the rect of the main blocks on each page and look for:
   - blocks wider than the screen or starting off-screen
   - two blocks whose rects overlap
   - a scroll area squeezed to a sliver
   - very small text
   - inputs under 16px (iOS Safari zooms the page when such a field is focused)
4. **Write the phone rules, rebuild, then re-measure the phone pages.** Walk the real flows by touch, not just page loads.
5. **Re-take the desktop baseline and diff it against "before".** Zero differences is the pass mark.
6. Push, then check the live URL.

## Budget warning (this is what went wrong the first time)

The session spent its tool calls on auditing and on the desktop comparison.
The stylesheet was built but never tested at phone width and never pushed, and the user got a "not finished" report.

- Measure all pages in one or two script runs, not one page per call.
- Write the stylesheet early. Keep enough calls for phone checks, the desktop diff and the push.
- If the calls are running out, ship the pages that are verified and say which ones are not.

## Phone problems reported on zhinang-tuan (390×844, before any fix)

As stated in the final report to the user. Figures are approximate; the raw measurements were not kept.

- **One-on-one chat**: the chat area was only about 200px tall, the life timeline took most of the screen, and the name and back button were not visible.
- **Themes**: the intro text and the large theme list overlapped.
- **Debate page**: the row of seats ran past both screen edges; the input was about 24px wide.
- **Home**: the first screen did not fill the viewport; the figures sat behind the question box.
- **Card draw**: cards were small and the answer text on the back was too small.
- **Stories**: footnote text was about 7–8px.
- **Several pages**: inputs under 16px.

## Rules written in `assets/mobile.css` (UNTESTED at phone width)

- `input, textarea, select { font-size: 16px !important; }`
- `.ag-crumb button, .ag-alt, .sd-back, .sd-share, .ag-link, .story-read` get a larger tap area via `::after` with `inset: -14px -8px`.
- Home, only when body has none of `subpage-mode` / `people-mode` / `result-mode`:
  `.home-hero { min-height: 100svh }`; `.home-figures` moved to the bottom, below the question box.
- One-on-one chat: a slim top bar (back, name, small portrait), the rest of the screen for the conversation, timeline collapsed.
- Themes: theme list first, the weekly topic below it.
- Debate page: seats share the screen width; the input gets its own line with the buttons on the next line.
- Card draw: cards about 76% of the screen width; larger text on the card back.

The file's exact selectors and values are in the repo (`assets/mobile.css`). Read it there; this list is a summary.

## Desktop diff: results and an open question

- 1280×720: all ten pages matched before and after.
  The Stories page showed 3 differing lines on one run and none on the re-run.
  The differing lines involved the `is-compact-story` class, which `assets/story-community-ui.js` adds and removes at runtime.
- 1600×900: nine pages matched. The People page showed 176 differing lines (`.poster-cutout`, `.poster-footer`, `.poster-caption`, `.poster-kicker` rects).
  Two "after" runs matched each other exactly.
  **The cause was not found.** Only one "before" run existed, so noise in that run could not be ruled out.
- To settle a diff like this: remove the `mobile.css` link, rebuild, snapshot again.
  If the diff stays, the stylesheet is not the cause.

## Reporting to her

First sentence: done or not done, plus the link. Then what changed per page in plain words.
If phone checks did not happen, say so directly; do not describe written-but-untested rules as fixed.
