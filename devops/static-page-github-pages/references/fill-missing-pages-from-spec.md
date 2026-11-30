# Completing a half-built multi-page app: gap audit → mocks → code

Use this when the user says an existing app is "只做了一部分", and asks you to find which pages are still missing against the product description (Notion, product docs, earlier mocks), design them in the existing style with gpt-image-2, then build them.

First done on `Evenna/morrow-platform` (student space), 2026-11-28. Project facts are at the bottom.

## Steps

1. **Find the repo and pull it.** The user may only say "我传到 GitHub 上了". List her repos by most recently pushed (`GET /user/repos?sort=pushed&affiliation=owner,collaborator`, token read from `/root/.fdl_token`) and check `/root` for an existing clone.
2. **Collect every source of "what should exist".** Read all of these before deciding what is missing:
   - product docs in the repo (page architecture, per-role page specs);
   - the design folder: mock images, `manifest.json`, design overview, and any `prompts.json` / `corrections.json` that hold the original style prompt;
   - the Notion page the user points to;
   - the implementation notes (`IMPLEMENTATION.md` or similar).
3. **Screenshot what is built now.** Serve the built folder locally, capture every existing route with puppeteer, and paste the shots into one contact sheet. Compare the sheet against the spec list.
4. **Write the gap list as a table** (page, route, what the spec says). Number new mocks so they continue the existing set.
5. **Generate one mock per missing page** with gpt-image-2 through the Venus gateway, passing the existing mocks as style references and reusing the original style prompt from the design folder. Look at every result before coding.
6. **Build the pages**, then screenshot each one and compare it to its mock.
7. **Save the design trail in the repo**: a dated folder under `docs/design/` holding the mock PNGs, the generation script, and a README table (page → route → what is still missing).
8. **Commit, push, check the live site, report.**

## What to do differently next time

- **Add pages; do not rewrite the module.** In this session the whole student-pages module was rewritten, which also changed the layout of the home and classroom pages the user had already built. Her standing rule is that approved designs stay as they are and only the named parts change. The report then had to offer a restore from git history. Add new routes and render functions next to the old ones and leave existing render functions alone.
- **Verify page by page, at full size, as you build.** The turn hit the tool-call limit with work unchecked: one new route was never screenshotted, three pages were only looked at as thumbnails, and a video play button did not play. Build two or three pages, screenshot each at full size, fix, commit, then move on. Push before the last few calls so the deploy check is not what gets cut.
- **Say what was not verified.** List unverified pages and stand-in content (hard-coded demo data, an audio file standing in for video) in the report.
- **When the request already says "先设计一遍，再用代码复刻", do both in one run.** Other notes in this skill say to wait for the user to pick a mock before coding. That applies when she asks to see designs. Here she asked for design and build together, so the mocks go into the repo and the build follows straight away.

## Reading the Notion page

- `web_extract` on the Notion URL returned about 500 characters. Opening it with `browser_navigate` and pulling the page text through `browser_console` returned about 3.9k characters.
- That was still only part of the page. Treat a Notion read as partial unless you can see the sub-pages and toggles in the text.
- Not tried: scrolling the page and re-extracting, or opening sub-page links one by one. Try those before falling back.
- When the read is partial, take the page list mainly from the repo's product docs and mocks, say in the report that Notion was only partly read, and ask for sub-page links so the list can be re-checked.

## ES-module apps: things that bite

- **Cache-bust queries on imports.** Modules are imported as `./student-pages.js?v=...`. After changing a module, bump the query where it is imported (here in `app.js`), or browsers keep the old file.
- **Reuse the app's own renderer for thumbnails.** The canvas artwork renderer was passed into the page module (`installStudentPages({art:artwork, state, ...})`) so portfolio thumbnails match the canvas.
- **Overlay pages over a canvas need a round-trip test.** Open the overlay, close it, and check the canvas still has its nodes and there are no page errors.
- **Floating buttons from the underlying app show through overlay pages.** Hide them when the overlay opens and check z-index.

## Puppeteer scripts as `.mjs`

- A bare `import puppeteer from 'puppeteer'` failed from a scratch folder. This path worked: `/root/node_modules/puppeteer/lib/puppeteer/puppeteer.js`. Launch with `--no-sandbox`.
- A small runner that takes `name|js-to-eval` pairs and screenshots after each eval covers most route and drawer states without one script per page.
- Local runs log 404s for `/favicon.ico` and for any backend endpoint that does not exist. Filter those out before calling something a page error.

## Deploy check when Pages is built by a workflow

- `POST /repos/<o>/<r>/pages/builds` returned 403 and `pages/builds/latest` returned 404. That is the workflow-mode tell described in SKILL.md. Here the workflow was healthy and the push deployed.
- Verify by fetching the changed JS and CSS from the live URL and grepping for strings that only exist in the new build.

## morrow-platform facts

- Repo `Evenna/morrow-platform`, clone at `/root/morrow-platform`, live at `https://evenna.github.io/morrow-platform/`.
- A student creative workspace / classroom platform. The app is a canvas workbench with the student space laid over it.
- Edits in this session were made directly in `dist/` (`student-pages.js`, `app.js`, `app.css`) and the live site picked them up. The repo also has `scripts/build-pages.mjs`; read it before assuming `dist/` is the only source.
- Other modules: `dist/model.js`, `dist/student-sync.js`, `dist/workbench.js`.
- Design folders: `docs/design/2026-11-03-学生工作区全套/` (the original 15 mocks, `设计总览.md`, `prompts.json`, `corrections.json`) and `docs/design/2026-11-27-学生空间补充/` (mocks 14 and 16–22, `generate.py`, README).
- Product specs: `docs/product/2026-11-04-各端页面与交互详细设计.md` and `2026-11-04-页面架构与交互流程.md`.
- Visual language: off-white background, Songti serif headings, thin-line column dividers, right-side drawers.
- Student routes added: `stage:<stage>`, `submit:<stage>`, `course`, `portfolio`, `showcase`, `teams`, `credits`, plus notification and credits drawers.
- Selectors: `.student-side [data-student-page=space]`, `[data-student-page=create]`, `.side-foot [data-student-drawer=credits]`, `#student-entry` (create/join form). Demo class code: `SPACE`.
- No backend: `/api/student/workspace` is not implemented, so all data is demo content in localStorage.
- Still not built after this session: teacher and admin sides, platform home / login / register, a public showcase page, a real backend.
