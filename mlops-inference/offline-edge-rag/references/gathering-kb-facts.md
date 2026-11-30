# Gathering a fact-checked knowledge base (offline RAG)

The KB is the real deliverable when a user asks for an offline science/exhibit
Q&A agent and stresses **完整/详尽** and **事实准确**. Retrieval quality is capped
by KB quality; garbage or hallucinated facts poison every answer.

## Flow that worked
1. **Derive the theme taxonomy from the source doc first.** For an exhibit, the
   brief already lists units, robot roles, and per-exhibit knowledge points.
   Extract N top-level themes (this session: 8 — lunar environment, spacesuit/EVA,
   comms, life-support, water, rover, psychology/habitation, base-ops) plus a
   dedicated "exhibit-specific" bucket (products, robot personas, interaction rules).
2. **Fan out `delegate_task` (3-way parallel) to collect REAL facts.** Each subagent
   returns a JSON array of candidate entries; instruct them to cross-check via
   `web_search` (Wikipedia `web_extract` was blocked this session — fall back to
   search + multiple sources). Subagents do NOT write to disk; they return data.
3. **YOU re-edit, don't mechanically merge.** ~170 raw candidates → ~68 clean,
   deduped, fact-checked entries. Re-editing is where accuracy and kid-friendly
   phrasing come from.
4. **Write one JSON file per theme** under `knowledge_base/`. Schema:
   `{topic, subtopic, question, answer(150-300字), tags:[...]}`.

## Numbers verified this session (reuse for any lunar-base KB)
- Earth–Moon one-way radio delay ≈ **1.3 s** (round-trip ≈ 2.6 s); mean distance ≈ **384,000 km**.
- Surface gravity ≈ **1/6 of Earth** (≈ 1.62 m/s²).
- Day/night surface temps ≈ **+127 °C sunlit / −173 °C dark**; permanently-shadowed craters can go below −200 °C.
- Synodic month ≈ **29.5 days**; a non-polar site sees ~2 Earth-weeks continuous day then night.
- Water ice confirmed in **south-pole permanently-shadowed regions**, mixed into regolith (not drinkable ice blocks).
- Relay: **鹊桥 / Queqiao** relay satellite (Chang'e-4, farside comms); rovers **玉兔/玉兔二号 (Yutu)**.
- ISS **ECLSS**: electrolysis of water for O₂, **Sabatier** reaction, molecular-sieve CO₂ scrubbing; **Veggie** plant experiment.
- Low-g **loping** gait; rover metal mesh (airless) tires.
- Lunar dust: sharp (no wind/water erosion), abrasive, clings, degrades seals/optics/joints.

## Rules
- Never invent an award, a mission, or a number. If unsure, search; if still unsure, omit.
- Exhibit-specific entries (robot names, personas, interaction flow, per-unit props)
  belong in the KB too so the agent can answer "这个展项是干嘛的" and speak in-character.
