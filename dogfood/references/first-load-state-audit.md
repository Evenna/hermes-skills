# First-Load State Audit (empty vs. seeded demo)

When asked "is the page empty, or does it show example/placeholder content?" / "what does a
first-time visitor see?" — you often do NOT need a browser. For client-side tools (especially
`localStorage`-backed single-page apps), the answer is deterministic and lives in the source.
Read the code instead of guessing or screenshotting.

## Trigger phrasings
- "里面是不是空的，还是填了示例内容"
- "用户首次打开是空的吗"
- "does the canvas/form/dashboard start blank for a new user?"
- "is this seeded with demo data or empty?"

## Method (source-read, fast and exact)

1. **Clone shallow**: `git clone --depth 1 <repo> /tmp/<name>` (GitHub Pages repos are static).
2. **Locate the tool page**: `search_files(target=files, pattern="*.html")`. The interactive
   tool may be a standalone HTML file under `skills/.../assets/`, `tools/`, etc. — NOT just the
   top-level `index.html`. Static marketing sections in `index.html` are usually hardcoded and
   trivially non-empty; the real question is about the *interactive* tool's runtime state.
3. **Find the state initializer**, not the markup. Grep the `<script>` for these names — they
   are the load-order decision points:
   - `loadState` / `initState` / `getInitialState`
   - `localStorage.getItem(...)` and the `storageKey` constant
   - `bundledState` / `defaultData` / `seedData` / `sampleData` (the demo payload)
   - `emptyData` / `blankState` (the empty template)
   - `hasContent` / `hasCanvasContent` (the "is the saved blob non-empty" guard)
4. **Trace the fallback chain.** Canonical pattern:
   ```js
   function loadState() {
     const saved = JSON.parse(localStorage.getItem(storageKey) || "null");
     if (saved && hasContent(saved.data)) return saved;   // returning visitor
     return cloneBundledState();                            // FIRST visitor -> demo, NOT empty
   }
   ```
   The branch taken when `localStorage` is empty (first visit / incognito) is the answer.
   - Returns `cloneBundledState()` / a populated object → **first-time user sees pre-filled demo**.
   - Returns `emptyData()` / `{}` → **first-time user sees blank fields**.
5. **Inspect the demo payload** if it's the seed branch: how many fields are filled, and does a
   `current`/`step`/`activeTab` index jump the user mid-flow (e.g. `current: 9` lands on the last
   stage with everything filled) rather than at step 0.

## Pitfalls
- **`emptyData()` existing ≠ first load is empty.** A blank-template function often exists only
  for a manual "clear/reset" button. Confirm which branch `loadState()` actually returns on the
  cold path before concluding.
- **Don't conflate hardcoded HTML sections with tool state.** `index.html` workflow/step blocks
  are static content; the seed-vs-empty question is about the JS-rendered tool.
- Grep can miss when code uses unexpected names — if `localStorage`/`state` don't match, list the
  `<script>` region directly (`grep -n "script\|function\|const " file.html`) and read from there.

## Reporting
State the first-load result in one line up front ("Not empty — every first-time visitor sees the
full <topic> demo, landing on step N"), then cite the exact function + line range as evidence.
If the user's intent is the opposite of what the code does, offer the one-line code change to flip
it (e.g. swap `return cloneBundledState();` for `return { current: 0, data: emptyData() };`) and
warn about the side effect (losing the demo).
