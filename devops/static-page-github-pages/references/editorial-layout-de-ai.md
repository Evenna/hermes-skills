# Making a detail/reading page feel less "AI" (editorial magazine layout)

Trigger: Evenna says a layout is "AI味太重" or "不高级、没设计感". This came up on the space-cook idea-detail page, the one you get after expanding a sticky note.

## What reads as "AI" to her (remove these)
- Emoji badges (🌶 ✨ 🔥) and rounded pill chips (`算子 · X`, `载体 · X`).
- Rounded boxes and cards stacked one after another, all with the same weight.
- Little bold section labels over grey paragraphs. A "label: paragraph" list repeated six times.
- A tinted blockquote with a coloured left border.
- An evenly split 50/50 grid: image on the left, a wall of text on the right.
- Score emoji such as 🔥🔥🔥.

## Editorial recipe that shipped (space-cook v33ed, `editorial.css` + `renderIdea` in journal.js)
Use a black/white/grey palette with hairline rules and a serif face (Noto Serif SC) for headings. Set small Latin labels in Space Grotesk, uppercase, letter-spacing .18em. Give the page generous whitespace: 100px or more between sections.

1. **Top bar.** Back link on the left and a `01 / 04` pager with circular ←/→ on the right. Put a 1px solid ink rule underneath.
2. **Hero grid** `1.32fr / 1fr` with a 64px gap.
   - Left: a tall image (4:5) that stays `position:sticky`. Caption reads `FIG. 01 · 概念示意`.
   - Right, top to bottom:
     - A giant outlined numeral: 128px, `color:transparent; -webkit-text-stroke:1px`.
     - A kicker line, e.g. `第 03 轮 · 野点子`.
     - A serif title at `clamp(34px,3.6vw,52px)` with `text-wrap:balance`.
     - A lede at 17px with line-height 1.9.
3. **Spec table, not chips.** Use a `<dl>` with an 84px label column and a hairline under each row: 为谁 / 需要验证 / 下一步 / 载体 / 手法. Show a score as 5 thin bars (`<b>` filled, `<i>` empty), never emoji.
4. **Primary CTA.** A square black block button with a serif main line and a small sub-line, plus an arrow that slides 4–5px on hover. The secondary action is an underlined text link.
5. **Pull quote.** Use a large serif blockquote (24–34px) indented 12%, with a big orange `"` glyph. Give the figcaption an em-dash rule.
6. **Three columns.** Run 怎么运作 / 矛盾怎么解 / 值得争论的 across the full width. Each column gets a `01 HOW IT WORKS` mono label and a serif h3, and columns are split by vertical hairlines.
7. **Ingredients index.** Lay it out like a table of contents. Each row has a 76×56 thumbnail (greyscale, colour on hover), kind + ID, a bold name, and a one-line contribution note. Each row is a button that opens the material.
8. **Giant "Next →".** At the foot, show the next title in big serif; it translates on hover.
9. **Motion.** Stagger entrance for the head children, quote, columns and index rows: `translateY(14px)`→0, 620ms, 45ms step. Skip it under `prefers-reduced-motion`.
10. **Mobile (≤860px).** Collapse to one column, drop the sticky behaviour, use a 4:3 image, stack the columns with bottom hairlines, and make the index rows a 2-column grid.

Ship it as a separate CSS file loaded last, so it overrides older styles. Keep the old helper function names if other views call them.

## Dark-theme variant: side-panel timeline + reader modal ("还是有点复杂，不够简约高级")
This came up on zhinang-tuan / Dear Socrates. It is the same de-AI instinct applied to a dark warm-brown and gold app. Evenna judged the life-timeline side panel (next to 1:1 chat / roundtable) and the user-story detail modal "too complex". Treat that as a request to strip structure, not to restyle it. The version that shipped (`38d1a54`) did the following.

**Side-panel timeline (`assets/advisor-life.js/.css`):**
- Removed the vertical rail, the dots, the per-event card boxes and the glow.
- Each row is now just `year | event title`: tabular serif year, gold at low opacity, with a 1px hairline between rows. Rows are about 39px tall.
- The event detail is collapsed by default (`max-height:0; opacity:0`). It expands slowly on hover, or when the advisor mentions the event in chat.
- A mentioned event only lights its year to full gold. Above the list sits one quiet line, `MENTIONED  A · B · C`, in small caps with middots. No pill chips.
- Header: serif name plus a single italic quote line. No badge stack.
- "Works" uses the same row style as the events. Don't introduce a second visual system.
- Persona switcher tabs became plain text with an underline on the active one. No pills.

**Story reader modal (`assets/story-community-ui.js` + `story-community.css`):** one narrow editorial column, in this order:
1. Tiny avatar and one meta line.
2. Serif title.
3. The original question in italic.
4. TL;DR paragraph.
5. One-line stance per advisor (name, dash, sentence).
6. "Stuck on / Landed on / After" as a 2-column definition list: small label on the left, prose on the right.
7. The full conversation expanded inline, with no "show conversation" click. Drop the bubbles: speaker name in small caps, then the text. The asker's turns get a thin gold left rule.
8. Like / comment / share as text links plus one "Ask your own" button, all on one row.
9. Comments.

Also removed: the big gold summary card, avatar chip clusters and emoji icons. The entrance animation was slowed down.

### Round 2 (`2b1b6db`): "还是不够简约… 名字在人物那里就已经写了"
The round-1 layout above was still rejected. What she objected to, and what shipped:
- **Duplication is the main offence.** If something appears twice on screen (name on the portrait AND in the chat header AND at the top of the timeline; the question as the headline AND as the first transcript line), delete every copy but one. Before shipping, list each piece of info on screen and confirm it appears once.
- **1:1 chat:** hide the whole `.person-chat-header` (title + hint). The name lives only next to the portrait, with a single line under it (era only, not domain · archetype · era). Messages have no bubbles: a small uppercase label (surname only for the advisor, "You" for the user) and plain 15px text. The user's turns get a 1px gold left rule. The empty state is the advisor's own quote in centred italic serif (from `PERSON_TIMELINES[slug].quote`), not "You can ask me…".
- **Timeline: she WANTS one thin vertical line running top to bottom.** Round 1 removed the rail, and that was an over-correction. Shipped CSS v12:
  - `ol::before` is a 1px gradient line (gold .45 → .12).
  - Each event has a 4px hollow dot, a small year above it, and a 12.5px title. There are no row hairlines.
  - The header, the `MENTIONED` line and the section titles are removed. Works are plain italic lines at the bottom.
  - A mentioned event's dot, year and title all turn gold.
  - Lesson: "simpler" means fewer kinds of element. Keep the one structural device she named.
- **Story reader:** kicker (`name · date`) → serif question as the headline → ONE muted summary paragraph (`conclusion || tldr || context`) → hairline → **the full original transcript**. Removed: the per-advisor stance list, Stuck/Landed/After, the italic original question, and avatars.
  - In the transcript, drop the first user turn if it normalises equal to the headline question.
  - Show the speaker label only when the speaker changes (`.is-cont`).
  - System turns are tiny centred caps.
  - The actions row and comments stay at the end.

Principle: when she says "不够简约" about a panel that already looks themed, delete containers (rails, cards, chips, bubbles) and let hairlines and type hierarchy carry the structure. Reveal secondary detail progressively instead of showing it all.

**Verification when the vision/screenshot-review call is blocked:** don't stall. Assert the layout with DOM metrics from puppeteer:
- `getBoundingClientRect` of each section in order (no overlap, sane widths of about 500px for a 620px panel).
- Row height, and that the detail starts with opacity 0.
- That the mention-highlighting returns the expected hits.

For the timeline, call `window.AdvisorLife.render(root, slug, {name, meta})` directly after adding `show has-life` to `#personChat`. `openPersonChat()` silently no-ops if `state.people` isn't loaded yet. Tell her you couldn't eyeball the final render and ask her to look.

## Concurrent sessions on the same repo (space-cook)
Other sessions push to the same repo, and in this case another session rewrote the very same `renderIdea`. When `git rebase` conflicts:
1. `git rebase --abort`.
2. Save your commit on a branch (`git branch -f mine HEAD`).
3. `git checkout --detach origin/main`.
4. Read their new version and list the features it added. Last time: a back button with `currentRoute.from` labels, `hasReport`/`pendingReport` deep-research states, `startThinkTicker`, and the `#researchLine` id.
5. Re-apply your change on top of theirs and keep every one of those hooks.
6. Take their version tag as the base: a new suffix like `-33ed`, or a bigger number.
7. Mention in the reply that their features are preserved.

Never resolve the conflict by taking your side of a function another session just rewrote.
