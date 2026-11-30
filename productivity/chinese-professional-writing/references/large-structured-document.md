<!-- Absorbed from former standalone skill `large-structured-document` (curator consolidation). Support-file paths below are relative to the `chinese-professional-writing` skill root. -->

# Large Structured Document

Producing a big organized document (often from a raw transcript, notes, or research dump) in a chat-tool environment where a single tool call is capped.

## THE HARD LIMIT (read first — this is the #1 failure)
A single `write_file` (or any tool call) whose arguments exceed **~8K tokens** will **stream-timeout mid-call**. The write silently does NOT execute, and you get "stream stalled". Retrying the same giant call fails the same way.

**Do NOT try to write a whole long document in one `write_file`.** Build it incrementally:

### Skeleton-then-append pattern (mandatory for long docs)
1. **First `write_file`** — write only the title, the metadata/说明 block, and the first 1–2 sections. Keep it small (a few KB).
2. **Then `patch` (mode=replace) repeatedly** — append each subsequent section by matching on the current last line of the file and replacing it with `<last line>\n\n<new section>`. Each patch stays well under the token cap.
   - Pick an `old_string` that is unique and is literally the last line of the file so far (e.g. a distinctive sentence ending the previous section).
   - Put the whole new section in `new_string`.
3. Keep each chunk to roughly one top-level section (~2–4KB). If a section is itself huge, split it across two patches.
4. **Verify at the end**: `wc -l` + `wc -c` the file to confirm all sections landed.

Rule of thumb: if the finished doc will be >~1500 lines or >~20KB, plan for skeleton + 5–8 patch appends from the start. Announce nothing to the user about the mechanics — just deliver the finished file.

## Delivering the file
- Send it into the current chat with `MEDIA:/absolute/path/to/file.md` (per user's standing rule: files go to the current Discord chat, never another channel/DM).
- Give a compact chapter-list summary in the message body so the user sees the shape without opening the file.

## Interview / oral-history → book material (common application)
When the user gives a 访谈稿/口述 transcript and wants it "梳理成一份文件" for later writing:

**Structure that works well:**
1. **人物档案** — a table: who each speaker is, birth year, relationships (爷爷/奶奶/太爷/兄弟…). Disambiguate WHO is speaking, since Chinese family transcripts blur 我/爷/奶.
2. **时代坐标轴** — the big-history backdrop the narrator lived through, as a dated bullet timeline. Flag it as *亲历者视角/记忆*, not verified fact.
3. **Chronological life-stage chapters** — childhood → work → marriage → career peaks → setbacks → later life. One theme per chapter.
4. **Theme chapters** that cut across time — e.g. 人脉/处世哲学, 家庭亲情, 房子, specific dramatic characters.
5. **金句 blocks** — pull the narrator's vivid original lines verbatim (keep dialect words: 咥、洼、部子乡党…) so the writer can restore voice.
6. **写作建议 section** —叙事主线 options, high-value "名场面" list, and a **待核实清单** (uncertain names/years the user should re-ask the elders).

**Pitfalls specific to this task:**
- Old people's years/causal claims drift ±1–2 years and mix up history; mark shaky facts "（待核实）" rather than presenting them as certain.
- Preserve dialect/口语 words instead of over-standardizing — they are the value for a book that wants to capture voice.
- Explicitly resolve pronoun ambiguity: label each anecdote with which family member it is about.
- End by offering concrete next steps (金句词汇表 / 分章大纲 / 扩写某个名场面 into a sample passage) — the user usually wants iterative deepening.
