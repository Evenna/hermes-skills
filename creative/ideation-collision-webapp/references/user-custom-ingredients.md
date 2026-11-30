# User-written ingredients ("自定义卡"): the accepted UX is a spice jar, not blank cards on the map

## History (space-cook, 2026-11-28)
- **v45, rejected as "不太好看":** each zone had a dashed blank card in the slot nearest the pan, in the zone colour. Clicking it opened a small form anchored to it. The user-written cards then took the next slots and the original cards moved aside. It worked functionally, but four dashed placeholders cluttered the collage.
- **v48 (deployed as -50), the user's spec:** "锅旁边加一个调料桶, GPT image 生成和锅一样风格的; 点击调料桶 → 弹窗输入 → 点「加入锅中」→ 东西加到锅里". The user also wants the item to go **straight into the pot** with no intermediate "place it on the table" step.

## Implementation (mycards.js, loaded before journal.js)
- Storage is localStorage `spacecook.mycards.v1`. IDs are `IE|SC|CH|HT-9xxx`, and `window.isMyCard` tests for them. `register(c)` sets `clues.set(id,{kind,item})` and creates a canvas node. `toItem()` appends `（学员自写，未核实）` so the LLM knows the card was written by a student and not verified.
- `layoutMine()`: user cards take the zone's SCATTER slots in order, starting nearest the pan (no blank card any more), and the base cards in those slots are skipped.
- Jar: `<button id=spiceJar class=spice-jar><img src=assets/kit-jar.webp></button>`, appended to `#stage`, so it moves and scales with the pan. CSS: `left:110%;top:42%;width:33%`, add `pointer-events:auto`, because `.stage` is `pointer-events:none`. Use a drop-shadow, tilt it on hover or while open, and hide it in `body.cook-mode` and `body.journal-open`.
- Modal `.mine-form.jar-form`, fixed beside the jar (flips left if there isn't room):
  - **Kind tabs in a 2×2 grid.** In one row of four, 「可借鉴的机制」 got clipped.
  - The fields for each kind come from `FORM`.
  - Labels have `min-width:4.6em` so the inputs line up.
  - Image upload is optional. If no image is given, `borrowImg` picks the same-kind image whose text overlaps the most.
  - The button reads 「加入锅中」.
  - Esc or a click outside closes the modal. The last kind used is remembered.
- On submit:
  1. `mine.push` → `save()` → `register` → `refresh()`.
  2. Wiggle the jar.
  3. `addToPot(clues.get(id),{x,y,scale:.4,rot:-14})`, with the origin at the jar's mouth. This reuses `landIngredient`, so the item flies into the pan.
  4. `persistPot` keeps it after a reload.
- Delete: the 「删掉」 button in the expanded card's detail.

## Test (puppeteer, local and then live)
Steps: clear both LS keys → reload → assert 0 `.blank-card` → click `#spiceJar` → click tab `[data-k=scene]` → type into `.mf-fields input:not([type=file])` → click `.mf-ok` → assert the id is in `__sc.state.pot` and the form is gone. Repeat for challenge. Reload and assert both ids are still in the pot. No pageerror.

## Pitfalls
- The repo is shared with another session, which may already have used the version number you planned (here -49). After the rebase, run `grep -o 2026...-NN index.html | sort | uniq -c` and bump past theirs so caches refresh.
- The vision model rated the generated jar slightly more photoreal than the pan. Say so to the user and offer a flatter redo rather than claiming it matches perfectly.
