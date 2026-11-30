# Configuring Hermes Native Tool Backends

(Absorbed from the former `hermes-native-tool-backends` skill.)

When the user asks you to "install a web-search skill / MCP" or "give yourself the ability to X", **first check whether Hermes already has a native toolset for X that just isn't wired to a backend.** It usually does. Configuring the built-in backend beats installing a third-party skill/MCP: no extra dependency layer, no separate credential, and it lights up the tools you already advertise (`web_search`, `web_extract`, etc.).

## The pattern: "enabled but no backend"

Many Hermes toolsets are **enabled** yet produce nothing because their backend key is empty. Symptom: `web` shows `✓ enabled` in `hermes tools list`, but `config.yaml` has `web.search_backend: ''`. The tool is a no-op until a backend is set.

## Diagnosis workflow

1. `hermes tools list | grep -iE "web|search|extract"` — confirm the toolset is enabled.
2. Read the relevant config section — the backend key is what matters, not the enable flag:
   `grep -A4 "^web:" ~/.hermes/profiles/<profile>/config.yaml`
3. When the CLI doesn't document the valid backend values, read the source. Hermes is pip-installed at **`/usr/local/lib/hermes-agent/`** (find it via `python3 -c "import tools.web_tools as m; print(m.__file__)"`). The backend allow-list lives as a literal set in the provider-selection function.

## Web search / extract backends (as of 2026)

Valid `web.search_backend` / `web.extract_backend` / `web.backend` values:
`parallel, firecrawl, tavily, exa, searxng, brave-free, ddgs, xai`

- **`ddgs` — DuckDuckGo, ZERO api key, free.** Best default when the server has open internet. Requires the `ddgs` pip package: `pip install ddgs`. Availability is driven purely by whether `import ddgs` works (no env var). Search-only — extract falls back to it too but DDG is a search engine.
- `searxng` — needs `SEARXNG_URL` (self-hosted or public instance).
- `brave-free` — needs `BRAVE_SEARCH_API_KEY` (Brave free tier).
- `tavily`/`exa`/`parallel`/`firecrawl`/`xai` — paid, need their respective API keys.

Per-capability override exists: `web.search_backend` (search only) vs `web.extract_backend` (extract only) vs `web.backend` (shared fallback). You can mix, e.g. SearXNG for search + Firecrawl for extract.

## Recipe: enable free web search via ddgs

```bash
pip install ddgs
# verify it actually returns results (DDG sometimes rate-limits):
python3 - <<'EOF'
from ddgs import DDGS
with DDGS() as d:
    r = list(d.text("test query", max_results=3))
print("RESULTS:", len(r))
EOF
hermes config set web.search_backend ddgs
```

Then **verify end-to-end**, don't trust the config write alone:
```bash
# Confirm Hermes resolves the backend:
python3 -c "import sys; sys.path.insert(0,'/usr/local/lib/hermes-agent'); from tools.web_tools import _get_search_backend; print(_get_search_backend())"
# Full chain — force a clean session to actually call the tool:
timeout 150 hermes chat -q "Use web_search to find X, list top 3 titles+links. Must really call web_search." -t web --provider <your-provider> 2>&1 | tail -30
```
A passing run shows a `🔍 search` tool line with real results.

## Pitfalls

- **Config changes need a fresh session.** Tool/backend config is read at session start, never mid-conversation (protects prompt caching). Your *current* session won't have the newly-wired tool — spin up `hermes chat -q ... -t web` in a subprocess to prove it works, or tell the user to `/reset`.
- **Don't reach for a third-party skill/MCP first.** For search/extract/vision/STT/TTS, Hermes has native backends. A new skill or MCP is a heavier, redundant answer to "give yourself web search."
- **Network reachability changes over time.** Don't hard-code "DDG/Bing is blocked here" as a durable belief — re-test connectivity (`curl -s -o /dev/null -w "%{http_code}" -m 8 <url>`) before concluding the server is walled off. A past block may have lifted.
- **Verify the free backend actually returns rows**, not just that the package imports. DDG/SearXNG public instances rate-limit; a 200 on the homepage ≠ working search.
