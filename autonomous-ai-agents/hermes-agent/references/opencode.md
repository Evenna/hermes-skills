# OpenCode CLI — Hermes Orchestration Reference

Use [OpenCode](https://opencode.ai) as a provider-agnostic autonomous coding agent.

## Prerequisites

- Install: `npm i -g opencode-ai@latest` or `brew install anomalyco/tap/opencode`
- Auth: `opencode auth login` or set provider env vars (`OPENROUTER_API_KEY`, etc.)
- Verify: `opencode auth list` — should show ≥1 provider
- Binary check: `which -a opencode` — pin explicit path if PATH mismatch suspected

## One-Shot Tasks (No PTY Needed)

```bash
terminal(command="opencode run 'Add retry logic to API calls and update tests'", workdir="~/project")
terminal(command="opencode run 'Review this config' -f config.yaml", workdir="~/project")
terminal(command="opencode run 'Refactor auth' --model openrouter/anthropic/claude-sonnet-4", workdir="~/project")
```

## Interactive Sessions (Background + PTY)

```bash
terminal(command="opencode", workdir="~/project", background=true, pty=true)
# Returns session_id

process(action="submit", session_id="<id>", data="Implement OAuth refresh flow")
process(action="poll",   session_id="<id>")
process(action="log",    session_id="<id>")
process(action="write",  session_id="<id>", data="\x03")   # Ctrl+C to exit
```

**CRITICAL:** Do NOT use `/exit` — it opens an agent selector dialog. Use Ctrl+C (`\x03`) or `process(action="kill")`.

## Common Flags

| Flag | Use |
|------|-----|
| `run 'prompt'` | One-shot, exits when done |
| `--continue` / `-c` | Continue last session |
| `--session <id>` / `-s` | Resume specific session |
| `--model provider/model` | Force specific model |
| `--format json` | Machine-readable output |
| `--file <path>` / `-f` | Attach file to message |
| `--thinking` | Show model reasoning |

## PR Review

```bash
terminal(command="opencode pr 42", workdir="~/project", pty=true)
```

## Session & Cost Management

```bash
opencode session list
opencode stats
opencode stats --days 7 --models anthropic/claude-sonnet-4
```

## Pitfalls

- `opencode run` does NOT need pty; interactive TUI does
- `/exit` is NOT valid — use Ctrl+C or kill
- PATH mismatch can select wrong binary — pin with `$HOME/.opencode/bin/opencode`
- Enter may need pressing twice in TUI (finalize text, then send)
- Never share one workdir across parallel sessions
