---
name: memory-curation
description: Keep the Hermes `memory` store a continuously-curated, priority-sorted runbook instead of an ever-growing log. Load when the memory store is near its char cap (>80%), when saving a new durable fact, or when you notice stale/duplicate/low-signal entries. Adapted from the open-source `blader/napkin` Claude-Code skill (582★) to Hermes's native memory tool.
tags: [memory, curation, self-improvement, napkin, note-taking]
---

# Memory Curation (napkin discipline for Hermes memory)

Adapted from **blader/napkin** (github.com/blader/napkin, Codex, v6.0.0). The original maintains a per-repo `.claude/napkin.md`. Hermes already has a native cross-session `memory` tool — so apply napkin's *curation discipline* to that store instead of creating a competing markdown file.

**Core idea: memory is a live knowledge base for future speed & reliability, NOT a history file.** Every fact must still matter in a week. If it'll be stale in 7 days, it does not belong in memory.

## When this triggers

- The injected memory store is near its cap (the header shows e.g. `88% — 1,957/2,200 chars`). At >80%, curate before adding.
- You're about to save a new durable fact — check it's not a duplicate / doesn't belong in a skill instead.
- You spot stale, duplicated, or low-signal entries while reading memory.

## Curation pass (do this, don't announce it)

When memory is full or messy, run a curation pass with the `memory` tool:

1. **Re-prioritize** — highest-value facts first (user preferences & recurring corrections > environment facts > procedural notes).
2. **Merge duplicates** — collapse two entries about the same topic into one `replace`.
3. **Remove stale** — anything about completed tasks, PR/issue numbers, "fixed X", finished phases → `remove`. Those live in session_search, not memory.
4. **Compress** — tighten wording. Drop filler. Keep the actionable core.
5. **Prefer fewer high-signal entries** over broad coverage.

## What qualifies for memory

- User preferences, habits, pet peeves, communication style, corrections ("don't do that again").
- Stable environment facts (OS, tools, project layout, provider config).
- Non-obvious tactics/quirks that repeatedly work in *this* setup.

## What does NOT qualify (route elsewhere)

- One-off task progress, session outcomes, completed-work logs → these belong in the session DB (session_search recalls them). Never in memory.
- A reusable *procedure / workflow / commands* → belongs in a **skill**, not memory. If a memory entry is really a how-to, promote it to a skill and delete the memory line.
- Raw data dumps, easily re-discovered facts, trivia.

## Entry style

- Declarative facts, not imperatives. "User prefers concise replies" ✓ — "Always be concise" ✗ (imperative phrasing gets re-read as a directive and can override the current request).
- Concise and action-oriented. Where a fact implies a correction, encode the "do instead" inline (e.g. "别再给服务器IP直链——正解:让用户生成token贴给助手推").

## Pitfalls

- **Don't duplicate the native tool.** Hermes memory ≠ a new markdown file. Use the `memory` tool (`add`/`replace`/`remove`), not a `.claude/napkin.md`.
- **Cap awareness.** The store has a hard char budget. When it's ~90% full, every `add` should be paired with a `remove`/`replace` of something staler. Net-zero or shrink.
- **Two stores.** `target='user'` = who the user is; `target='memory'` = your own notes. Keep facts in the right one.

## Attribution
Concept: napkin by blader (MIT-spirited, credit the author). This skill ports its "curate, don't log; priority-sort; cap; action-oriented" rules onto Hermes's memory tool.
