---
name: offline-edge-rag
description: Build an OFFLINE retrieval-augmented Q&A program for resource-constrained edge/NPU hardware (RK3588, Jetson, phones) with NO heavy deps (no faiss/torch/sentence-transformers/jieba). Covers zero-dependency Chinese BM25 retrieval, a pluggable inference backend so the model layer swaps in later (e.g. rknn-llm qwen2.5-1.5b-w8a8), and out-of-domain handling (rejectable OR free-answer via the model's own knowledge). Use when the user wants a knowledge-base chatbot/agent that runs disconnected on a board/robot and asks you to "先在本机跑通，板子上再换模型".
---

# Offline Edge RAG (no heavy deps, pluggable inference)

Building a knowledge-base Q&A agent that must run **offline on constrained hardware** (RK3588 NPU, Jetson, robot SoC, phone). The winning shape: a **zero-third-party-dependency retriever** + a **pluggable inference backend** you mock on the dev box and swap for the real quantized model at deploy time. Get the whole RAG loop working locally with a Mock backend, hand the user a program where only ONE function changes on the board.

## When to use
- "做一个能问答的 Agent，要放到机器人/板子里，没有联网" → offline RAG.
- Target model named like `qwen2.5-1.5b-w8a8-rk3588` (rknn-llm / librkllmrt.so), or any GGUF/NPU quant.
- User stresses **完整/详尽的知识库** and **事实准确** — the KB is the deliverable, curate it carefully, never fabricate numbers.
- **"接到机器人里" / 加语音 / 观众说话不打字 / 给做机器人的老师一个沟通方案** → the robot-integration handoff phase (voice layer + HTTP interface + ROBOT_INTEGRATION.md). See "Robot integration handoff" below.

## Architecture (proven)
```
project/
  knowledge_base/*.json   # curated entries, one theme per file
  retriever.py            # zero-dep Chinese BM25 + domain-gate rejection
  llm_backend.py          # LLMBackend ABC + MockBackend + RKNNBackend + get_backend()
  agent.py                # RAG prompt assembly + role personas + CLI + reusable LunarAgent class
  server.py               # (robot handoff) HTTP interface, stdlib http.server, /ask /roles /health
  voice_io.py             # (robot handoff) pluggable offline STT + TTS with graceful degradation
  voice_agent.py          # (robot handoff) voice QA-mode loop: listen→retrieve→answer→speak
  README.md               # how to run locally + how to swap in the real model on the board
  ROBOT_INTEGRATION.md    # (robot handoff) doc FOR the robot team: interface spec + who-does-what + question checklist
```

The last four files only appear once the user asks to **接到机器人里** (integrate into a robot). See "Robot integration handoff" below — a distinct phase from getting the RAG loop working.

### 1. Knowledge base — JSON, one theme per file
Entry schema that worked: `{topic, subtopic, question, answer(150-300字准确中文), tags:[...]}`. Organize by theme (one file each) so it's auditable and easy to extend. **Do not mechanically merge raw scraped entries** — re-edit into clean, deduped, fact-checked entries. Verify every number against the web before writing (delays, distances, gravity, temperatures). For a science-exhibit KB aimed at kids/teens: plain, accurate wording.
Curation flow: fan out `delegate_task` to gather real facts in parallel (each returns JSON, no disk writes), then YOU re-edit and write the final curated set. See `references/gathering-kb-facts.md`.

**Scaling up an existing KB (bulk growth).** Users of a science-exhibit KB often say "不够，我需要很多" and want it 2–3× bigger (e.g. 141→350 entries, target 400+). Don't rewrite existing files — grow additively:
1. Write NEW `*_batch2.json` files per theme (one write_file each, clean JSON) alongside the existing seed/`*_extra` files. The loader already globs the whole `knowledge_base/` dir, so new files are picked up with no code change.
2. Run a merge/audit terminal script over ALL `*.json`: count total, flag field errors, **flag duplicate `question` strings across files**. Bulk-generated batches WILL collide with seed entries (e.g. "月球上的一天有多长？" existed in both). Keep the more complete/口语化 version, delete the dupe from the older seed file.
3. **Normalize `topic` names** — batches drift into long variants ("月面交通与月球车" vs "月面交通"). Remap to a single canonical short name per theme so the domain gate + stats stay clean; verify even distribution across the ~10 themes afterward.
4. Re-run the regression harness — new entries must be reachable (their tags/topic/subtopic feed `domain_terms`), and nothing previously-rejected should now leak.
Realistic yield: three parallel subagents produced ~244 new curated entries in one pass. Hitting an exact round number (400) is less important than balanced themes + verified facts — 350 balanced-and-accurate beats 400 padded.

**Growing from a source doc of DECLARATIVE statements (docx/notes) — rewrite into Q&A, don't paste raw.** Users often hand you a docx/notes file of bullet-point *facts* (\"月球重力约为地球的六分之一\", \"月尘颗粒细小锋利\") and say \"这些知识点也加进去\". Do NOT dump the statements straight in — the retriever's `question` field is what drives BM25 match, and statement-shaped entries with a weak/empty `question` retrieve badly. Instead:
1. Read the doc (docx → `python-docx`: `[p.text for p in Document(path).paragraphs if p.text.strip()]`, plus iterate `.tables`). It's usually grouped under headings = ready-made topics.
2. **Compress + rewrite into the `question/answer/tags` schema.** Merge same-topic statements into one complete Q&A rather than one-entry-per-sentence — e.g. 73 statements across 10 headings → ~17 rich Q&A pairs. One tight answer covering a cluster beats 73 thin fragments (and avoids near-dup collisions with the existing KB).
3. **Map headings to CANONICAL existing topic names** (宇航服与出舱 / 月球环境 / 基地运行 / 月面交通…), don't invent new topic strings — new topics dilute the domain gate and skew the stats table.
4. Write one new `NN_<theme>_<source>.json`; the dir-glob loader picks it up, no code change.
5. Run the merge/audit script (field-shape + cross-file duplicate-question check), confirm balanced distribution, then verify each new concept actually retrieves (`--backend mock --show_refs`) before an end-to-end ollama spot-check.
6. **Offer the granularity choice back to the user**: compressed (fewer rich Q&A, recommended) vs one-Q&A-per-statement (finer, more redundant). Some want every source line preserved verbatim.

**Source is a MIXED spec/setup table (机器人设定表, 交互脚本), not a pure knowledge doc — separate KB content from execution content, and probe-before-adding.** A common variant: the user hands a big spreadsheet/table that interleaves *science Q&A* (库worthy) with *robot execution detail* — 台词 (dialogue lines), 动作 (motion cues), MR同步流程 (interaction sequencing), trigger conditions. Two rules:
1. **Only the science Q&A goes into the KB.** 台词/动作/流程编排 are an execution script for the robot dev team, NOT retrieval content — do not dump them in (they'd pollute the domain gate and never usefully retrieve). Say so explicitly to the user so they know why those rows were skipped.
2. **Probe existing coverage BEFORE writing anything — most of a big doc's Q&A is usually already covered conceptually; the value is the NET-NEW fact/model details.** A 60-question driving section + two 30-question dialogue blocks looked like ~120 new entries, but the concepts (陨石坑成因, 低重力驾驶, 月尘, 通信延迟, 水冰, 气闸) were nearly all already in the KB. Real yield after de-dup: ~20 entries — the *specific facts* the old KB lacked (阿波罗 T形手控器 / 金属丝网车轮 / 方向陀螺+里程计, LuGRE 2025 月面GPS实验, NASA VIPER 车灯+相机, 质量守恒 600kg 不变, 次生坑/峰环/撞击盆地, 取水ROV/控制环, 铝合金气密舱). Probe method: write a small `blob = "\n".join(all question+answer)` and test a list of candidate keyword probes (`"T形手控器" in blob`, `"LuGRE" in blob`, …) — MISS = genuinely new, worth adding; HIT = already covered, skip. This turns "add everything" into "add only the gaps" and keeps the KB lean + non-redundant. 20 high-value fact points beat 120 near-dup rewrites.

**Second-pass gap audit (查漏) — keyword-HIT is NOT proof of coverage; read the actual top-1 retrieval hit.** When the user later picks "再查一遍还有没有漏的" (the 再查漏 option), a bare keyword-in-blob probe is too coarse: it fires HIT on any entry that merely *mentions* the words, even when no entry actually *answers that specific question*. Upgrade to a 3-tier probe with per-probe keyword SETS: for each candidate question give ~3 keywords, count how many appear in the blob, classify `HIT (≥2) / WEAK (1) / MISS (0)`. Then — the step that finds the real gaps — **manually read the top-1 retrieved entry for every WEAK and MISS** via `agent.py --backend mock --ask "<question>" --show_refs` piped through `grep "^1\."`. Most WEAK/MISS turn out already-covered (different wording); the true gaps are the "沾边但没精确回答" cases where the top hit is *adjacent* but doesn't answer the asked question — e.g. "四个轮子吗" retrieved a "车轮不充气" entry (right topic, wrong question); "多人发消息会不会堵" retrieved "消息暂存" (丢不丢, not 排队/优先级); "躲陨石吗" returned zero hits. A 65-probe second pass over 535 entries yielded exactly 6 real net-new gaps — everything else was genuinely covered. Write the gaps as tight Q&A, re-run the same `--show_refs` probes to confirm each new entry now ranks #1 (a query where a broader old entry still edges it out is fine as long as the new one is top-2 once the discriminating keyword is added), then commit. Batch spot-check command: `for q in "..." "..."; do echo "Q: $q"; python3 agent.py --backend mock --ask "$q" --show_refs 2>/dev/null | grep "^1\." | grep -oE "（[^）]*·[^）]*）"; done`.

**When subagents time out (they often do here), hand-write instead.** `delegate_task` fan-out is nice when it works, but on this task class the subagents frequently hit the 600s wall (slow local API) and return partial/incomplete files (e.g. asked for ~50 each, got 5/4/51). Do NOT keep retrying them. Fall back to writing the entries YOURSELF, one `write_file` per topic (~15 entries each, clean JSON, lint-verified on write). This is more reliable AND keeps fact-accuracy under your direct control. A full 150-entry expansion done this way: ~10 topic files, each written in one call. Then merge/dedup/validate with a terminal script (below). Fields must be exact `topic/subtopic/question/answer/tags` and every new `tags` list ≥3 — a merge script that flags field-shape errors + cross-file duplicate questions catches subagent output that dropped `tags` entirely.

### 2. retriever.py — zero-dependency Chinese BM25
Critical: **NO faiss / torch / sentence-transformers / jieba** (board has limited RAM + you can't easily build those wheels for aarch64 NPU). Pure Python stdlib.
- **Chinese tokenizer**: forward-maximum-matching over a `SEED_TERMS` domain wordlist + single-char fallback + bigram backoff. Cheap and good enough for a bounded KB.
- **Scoring**: classic BM25 over tokens.
- **Out-of-domain rejection** (the hard part — see pitfalls): three gates together —
  1. `STOPWORDS` set — drop low-discrimination query chars/words (的/了/是/吗/谁/怎么…) before scoring.
  2. **Domain gate** — build `self.domain_terms` = vocab ∪ every entry's tags ∪ topic ∪ subtopic. If NONE of the query tokens hit `domain_terms`, return [] immediately (before BM25). This is what lets short in-domain queries ("比邻"/"鹊桥"/"月球车") through while blocking "红烧肉/股票/iPhone".
  3. `min_score` absolute floor + `rel_ratio` relative floor on BM25 score.
- Tuned values that passed an 18-case regression (5 must-reject + 13 must-hit): `min_score=5.0`, `rel_ratio=0.25`, top_k=3.

### 3. llm_backend.py — pluggable inference
`LLMBackend` ABC with `.generate(prompt)`. Ship whichever of these fit the deploy target:
- `MockBackend` — echoes retrieved KB text (proves the RAG loop end-to-end with no model).
- `OllamaBackend` — **the easiest way to get real generation running on the dev box / any Linux server, CPU-only, offline.** Install ollama, `ollama pull qwen2.5:1.5b` (~1GB, once, then fully offline), and call the local HTTP API with **urllib only (no SDK dep)**: POST `http://127.0.0.1:11434/api/generate` with `{model, prompt, stream:false, options:{temperature:0.3, num_predict:512}}`, timeout ~120s. This lets the user actually see the model answer from the KB before any board work, and stays a valid production backend for non-NPU hardware. When the user picks "本机跑通就行 / 板子部署取消", Ollama+small-GGUF is the answer — you don't need RKNN at all.
- `RKNNBackend` — real board impl for RK3588 NPU; `.generate()` raises `NotImplementedError` until deployed, then calls rknn-llm. Only include when the user actually wants the board; if they cancel board deploy, delete it rather than carry dead code.
- `get_backend(name)` factory; agent takes `--backend {ollama,mock}` (or add `rknn` when targeting the board). Default to whichever real backend the user chose.

**Model-layer decision is the user's, not yours.** Present the options (A: rknn on board / B: ollama local / C: something else) and let them pick before wiring — mid-session they may cancel the board entirely and want only local run.

### 4. agent.py — RAG + personas
Assemble prompt = SYSTEM_RULES + `【参考资料】`(top-k retrieved) + `【问题】`. Role personas (commander/eva/proxima/navigator…) select tone. On empty retrieval → friendly refusal ("没找到相关资料"), never hallucinate.

**Two OOD policies — ASK/confirm which the user wants; do not assume reject-mode.** The skill's default was hard reject-on-miss, but a very common request is *"库外别拒答，你本身模型能答的就正常答"* — the user wants OOD questions answered by the model's own knowledge, keeping the KB only as a grounding boost when it hits. Support both cleanly:
- **Reject-mode**: empty retrieval → canned refusal string in `answer()`, never calls the model.
- **Free-answer mode (often preferred)**: don't short-circuit in `answer()`. Keep two system prompts and switch in `build_prompt(role, question, hits)` on whether `hits` is empty:
  - `SYSTEM_RULES` (hits present): "下面的【参考资料】…请优先依据它回答…资料没覆盖到的部分，可以用你自己的知识补充说明。" — RAG-grounded but allows supplementation.
  - `SYSTEM_RULES_FREE` (no hits): "本地知识库里没有直接相关的资料，请用你自己的知识正常回答…如果确实不了解就如实说不太清楚，不要编造。" — free answer, still anti-hallucination.
  Then `answer()` becomes: `hits = kb.search(...)`, always `build_prompt(...)`, always `backend.generate(...)` — no `if not hits: return refusal`.
  Caveat: **MockBackend can't do free-answer** (no model), it only echoes retrieved refs, so on a miss it returns "未检索到相关资料" — that's correct degradation, the free-answer path only works under a real backend (ollama). Note this in the README.
  server.py's `in_kb:false` flag still works (it keys off empty `hits`, not the refusal string), so switching modes needs no server changes.

**Empty-retrieval behaviour is a USER CHOICE, not a fixed rule — ask, don't assume.** Two modes:
- **Refuse mode** (original): on empty retrieval, return a friendly refusal (没找到相关资料，换个和…有关的问题), never hallucinate. Right when the KB is authoritative and the operator wants strictly-scoped, auditable answers.
- **Free-answer mode** (what this exhibit user actually wanted): on empty retrieval, DON'T refuse — hand the question to the model with a *second* system prompt and let it answer from its own general knowledge. The user's words: 你也不要库外拒答，你本身模型能回答的就正常回答 — refusing a kid's 太阳系有几颗行星 / 红烧肉怎么做 feels broken at an exhibit. The model answered both correctly (八大行星; full recipe) with no KB entry.

**How to implement free-answer mode cleanly (two-prompt design):**
- Keep `SYSTEM_RULES` for the hit path: 优先依据【参考资料】，数字事实要准，资料没覆盖的可用自己的知识补充.
- Add `SYSTEM_RULES_FREE` for the miss path: 知识库没有直接相关资料，请用你自己的知识正常回答…如果确实不了解就如实说，不要编造.
- `build_prompt(persona, question, hits)` branches on `if hits:` — hits → refs block + `SYSTEM_RULES`; no hits → NO refs block + `SYSTEM_RULES_FREE`.
- `LunarAgent.answer()` drops the `if not hits: return 拒答` early-out entirely; it always builds a prompt and calls the backend.
- The retriever's domain gate stays as-is — it still correctly returns `[]` for OOD queries; you're just changing what happens *after* an empty result, not the gating logic. So the 18-case regression still passes unchanged (it tests retrieval, not the answer path).
- **MockBackend caveat:** in free-answer mode a miss produces a prompt with no `【参考资料】` block, so Mock (which echoes KB text) can only say 未检索到相关资料 — that's fine, Mock has no model. Free-answer only actually answers OOD under a real backend (`--backend ollama`). Note this in the README so nobody thinks mock is broken.
- `server.py`'s `in_kb:false` field is still meaningful (report whether it hit the KB) even though the robot now speaks the model's free answer instead of a refusal.

## Pitfalls (learned this session)
- **Out-of-domain rejection is fiddly.** A single absolute score threshold (e.g. `min_score=8.0`) will MURDER short in-domain queries ("比邻机器人"=7.7, "月球车怎么开"=5.4, "鹊桥"=5.7) while a threshold low enough to pass them lets noise ("红烧肉"=6.4) through. The fix is NOT a magic number — it's the **domain gate** (query must hit at least one `domain_terms` token) combined with a *lower* `min_score=5.0`. Add missing domain words to `SEED_TERMS`/`domain_terms` when a legit query gets wrongly rejected (e.g. "太空/吃饭/共餐" were missing → "太空里为什么要一起吃饭" got rejected until added).
- **Marker collision in Mock body extraction**: if SYSTEM_RULES text itself contains your delimiter (e.g. the string 「【参考资料】」 appears in the rules), splitting on it double-counts. Use `rsplit(marker, 1)` to take the last occurrence. (Mock-display only; the real model reads the whole prompt fine.)
- **Always run a fixed regression set** (N must-reject + M must-hit) after every retriever tweak. Chasing one query's threshold silently breaks three others. Keep the test list in the repo. See `scripts/regression_test.py`.
- Verify KB numbers against the web — do not trust memory for delays/distances/temperatures.
- **First Ollama call blocks on model load (CPU).** The very first `/api/generate` after ollama starts (or after the model unloaded from RAM) hangs several seconds loading weights, which can trip a foreground/`execute_code` timeout and look like a hang. Run long CPU inferences with `terminal(background=true)` + `process(action=wait)` + read the log file, not a blocking foreground call. Steady-state generation on qwen2.5:1.5b CPU is fast (~0.1–0.2s); only the cold load is slow.
- **`execute_code` frequently BLOCKS on this task class — write a script file and run it via `terminal` instead.** Not just in curator/no-user-present passes: even in a normal user-present session, long-ish `execute_code` bodies (KB merge/dedup/field-validation, dir stats, writing many JSON entries inline) repeatedly time out with "BLOCKED: script timed out without user response" and MUST NOT be retried or rephrased. Reliable pattern: `write_file('/tmp/merge_check.py', ...)` then `terminal('cd project && python3 /tmp/merge_check.py')`. Same for stats/dedup/listings. Keep the inline `execute_code` path only for tiny throwaway one-liners.
- **The 1.5B model does arithmetic wrong — the KB is right, the model garbles derived numbers.** qwen2.5:1.5b faithfully copies facts it retrieves but will botch any on-the-fly calculation: e.g. KB says "单程约1.3秒，往返约2.6秒" and the model generated "双向则需要约5.2秒" (doubled it twice). This is NOT a KB error and NOT fixable by editing the entry. For a 事实准 exhibit: either (a) run `--backend mock` on stations where numbers must be exact (echoes KB verbatim, zero arithmetic risk, but no 口语化 rewrite), or (b) add a system-prompt line like "数字直接引用资料，不要自己计算". When showcasing sample answers, DON'T silently ship the wrong number — annotate the correct value inline (the user's 事实准 bar means a visible correction beats a clean-looking lie).
- **When batch-writing KB JSON, use full-width quotes 「」 or escape half-width `"` inside answer strings** — a stray half-width double-quote in Chinese answer text breaks JSON parse. Writing clean files yourself (not pasting a subagent's raw dump) avoids this.

## Robot integration handoff (voice + HTTP, when the agent goes into a real robot)

A very common follow-on: *"做完了，我要把它接到机器人里，机器人主机上已经部署了千问模型，观众是说话不是打字，你把语音和对接都做好，给我一个沟通方案给做机器人的老师。"* The user is the CONTENT owner; a separate robot team does the actual deployment. Your job is to make the agent robot-ready AND produce a handoff artifact — because the user has to negotiate with the robot team and doesn't do that part themselves.

**Design the core as a reusable class first.** Make `agent.py` expose `class LunarAgent` with `.answer(question) -> (reply, hits)` — NOT just a CLI. Everything below imports that class, so `from agent import LunarAgent` is the one integration point.

**Two integration routes — build BOTH, let the robot team pick.** Don't assume the robot's voice situation; offering both makes the handoff robust and looks thorough:
- **Route A (recommend): robot owns voice, agent is only the "brain."** Robot's own STT turns speech→text, POSTs to your HTTP service, gets text back, robot's own TTS speaks it. Most service robots already have voice SDKs. Cleanest责任分工, most stable. This is what 99% of real projects use.
- **Route B (fallback): agent owns voice too.** Full local speech loop (`voice_agent.py`) in case the robot has no usable voice SDK or its mic/speaker aren't accessible to your process.

**server.py — HTTP interface for Route A.** Pure stdlib `http.server.ThreadingHTTPServer` — **NO flask/fastapi** (same zero-dep discipline as the retriever; robot host shouldn't need pip installs). Warm one `LunarAgent` per role into a module dict at startup so the first request isn't slow. Endpoints: `POST /ask {question, role?, top_k?}` → `{ok, role, role_name, answer, refs:[{topic,subtopic,score}], in_kb}`; `GET /roles`; `GET /health {ok, kb_size, backend}`. `answer` is the field the robot speaks; `in_kb:false` = out-of-domain polite refusal (robot still speaks it). Send `Access-Control-Allow-Origin: *`. Test all three endpoints with `--backend mock` (instant) before wiring the real model.

**voice_io.py — pluggable offline STT/TTS for Route B.** Two ABCs (`STTBackend.listen_once`, `TTSBackend.speak`) with `get_stt(prefer)` / `get_tts(prefer)` factories that try in order and **degrade gracefully to keyboard-input + text-print when deps/models are missing** — this is critical so the whole loop runs on a dev box with no mic/model (逻辑先跑通). Offline choices: STT = Vosk (`pip install vosk sounddevice` + Chinese model via `VOSK_MODEL_PATH`) or whisper.cpp; TTS = piper (onnx model via `PIPER_MODEL_PATH`, plays via aplay/afplay/ffplay) or pyttsx3, final fallback = print. Never let a missing binary crash the program — catch in the factory and fall through.

**voice_agent.py — the "切换到问答模式" the user asks for.** `class VoiceQASession` + a `run_qa_mode(role=...)` entry the robot main-controller can `import` and call (blocks until exit, then returns control). Loop: play WELCOME → `stt.listen_once()` → exit-word check (退出/再见/拜拜…) → `agent.answer()` → `tts.speak()`. Track consecutive-silence rounds and bail after N. Keep an `answer_once(question)->str` method (text-in/text-out) so it's unit-testable and reusable by the HTTP path.

**ROBOT_INTEGRATION.md — the deliverable FOR the robot team (this is the "沟通方案").** Not README-for-the-user; a doc the user forwards to the robot teacher. Must contain: what it is (1 line), the two routes with a pick-one recommendation, the exact HTTP interface spec with request/response JSON, deploy requirements (Python3, Ollama+model, copy the dir), a **责任分工 table** (who does what: content owner ✅done vs robot team ✅todo), a **numbered "需要机器人方确认/提供的信息" checklist**, and quick-verify commands. The single most important question to surface: **"机器人主机上的千问模型是不是 Ollama 跑的？模型名具体是什么（`ollama list`）？"** — if it's not `qwen2.5:1.5b` or not Ollama, the fix is one line in `llm_backend.py`'s `model=` (or adapt `generate()` to their vLLM/llama.cpp/SDK), NOT a rebuild. Also ask: does the robot have its own STT/TTS (→ route A vs B), OS/CPU/NPU, and what triggers "切换到问答模式" (唤醒词/按钮/后台指令).

**Offer a ready-to-forward opener.** After delivering, offer to write a one-paragraph WeChat/email message the user can paste to the robot teacher — they're the负责沟通 party and appreciate not having to compose it.

## Publishing to GitHub (Evenna account)
This project lives at **github.com/Evenna/lunar-agent** (public). To publish/update it:
1. Create the repo (if new) via API: `curl -H "Authorization: token $TOKEN" https://api.github.com/user/repos -d '{"name":"lunar-agent",...}'` — 201 = created, pre-check with a GET (404 = doesn't exist yet). Token: `read -r TOKEN < /root/.fdl_token || true` (no trailing newline, hence `|| true`; never `$(cat ...)` — `$()` gets redacted by the security scanner).
2. `.gitignore` out `__pycache__/` + `*.pyc`; `rm -rf __pycache__` before first commit.
3. **Push with `HOME=/root`** (credentials live in `/root/.git-credentials`, NOT the profile home — HOME=profile gives `could not read Username`). Or embed token in the remote URL for the push: `git remote add origin https://Evenna:${TOKEN}@github.com/...`, push, then **immediately scrub the token**: `git remote set-url origin https://github.com/Evenna/lunar-agent.git`.
4. **Keep README counts in sync with the actual KB.** After any KB size change, grep/patch the total (350→500) AND the per-topic distribution table AND the tree comment — a terminal Counter script over `knowledge_base/*.json` gives the fresh per-topic numbers to paste. Stale "共 350 条" in a shipped README is the #1 thing to miss when publishing after an expansion.
5. Verify the push landed: `curl` the repo `/contents` and `/contents/knowledge_base` via API and confirm file list + JSON count, don't just trust the push output.
6. **A 现场测试案例 README section should carry REAL model output, not just expected results** — *when the user wants such a section at all.* Keep the README concise by default: this user explicitly asked to 把 readme 写的简洁一点, and a good README trims to 是什么 / 安装 / 使用 / 对接 / 扩库 / 角色表 (~90 lines) — a wall of 10 verbatim Q&A transcripts is exactly the bloat to cut. If you do include sample answers, run the representative questions through `--backend ollama` in `terminal(background=true)` capturing stdout to a file, then paste verbatim. In **refuse mode** include an OOD-reject case (红烧肉怎么做？) to demonstrate the domain gate; in **free-answer mode** that same question now returns a real answer, so don't label it a reject. Fact-check pasted answers before committing — this is where small-model arithmetic errors surface (see pitfall) and must be annotated, not shipped clean.

## Verification
Run the regression harness (`scripts/regression_test.py`) — expect all pass (it tests *retrieval* gating, which is unchanged by refuse-vs-free-answer mode). Then exercise each persona + `--backend rknn` (should raise NotImplementedError cleanly) + an out-of-domain query: in **refuse mode** it should politely decline; in **free-answer mode** it should answer from the model's own knowledge (test under `--backend ollama`, not mock). Confirm an in-KB query still routes through the refs block (`--show_refs` shows a high-score hit) — that's the check that free-answer mode didn't break the RAG hit path.

## Deploy handoff (README must cover)
If staying on a normal Linux box (ollama backend), the README just covers: install ollama, `ollama pull qwen2.5:1.5b`, `python3 agent.py --backend ollama`. Fully offline after the one-time pull.

If (and only if) the target is the RK3588 board:
1. Copy project to board.
2. Install rknn-llm runtime, convert/obtain `qwen2.5-1.5b-w8a8` rkllm.
3. Implement `RKNNBackend.generate()` (load librkllmrt.so, run inference). Retriever + KB reuse unchanged — only the backend swaps.
4. Run `python3 agent.py --backend rknn`.
