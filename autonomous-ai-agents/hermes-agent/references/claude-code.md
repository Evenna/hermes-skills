# Claude Code CLI — Hermes Orchestration Reference

Delegate coding tasks to [Claude Code](https://code.claude.com/docs/en/cli-reference) (Anthropic's autonomous coding agent CLI).

## Prerequisites

- **Install:** `npm install -g @anthropic-ai/claude-code`
- **Auth:** run `claude` once to log in (browser OAuth for Pro/Max, or set `ANTHROPIC_API_KEY`)
- **Console auth:** `claude auth login --console` for API key billing
- **SSO auth:** `claude auth login --sso` for Enterprise
- **Health check:** `claude doctor`; **update:** `claude update`

## Two Orchestration Modes

### Mode 1: Print Mode (`-p`) — Preferred for Most Tasks

```bash
terminal(command="claude -p 'Add error handling to all API calls in src/' --allowedTools 'Read,Edit' --max-turns 10", workdir="/path/to/project", timeout=120)
```

- Skips ALL interactive dialogs — ideal for automation
- Structured JSON: `--output-format json`; streaming: `--output-format stream-json --verbose`
- Session continuity: `--resume <id>` or `--continue`
- JSON schema output: `--json-schema '{...}'`
- Cost cap: `--max-budget-usd 0.50`; fallback: `--fallback-model haiku`

### Mode 2: Interactive PTY via tmux

```bash
terminal(command="tmux new-session -d -s claude-work -x 140 -y 40")
terminal(command="tmux send-keys -t claude-work 'cd /path/to/project && claude' Enter")
terminal(command="sleep 5 && tmux send-keys -t claude-work 'Refactor the auth module' Enter")
terminal(command="sleep 15 && tmux capture-pane -t claude-work -p -S -50")
terminal(command="tmux send-keys -t claude-work '/exit' Enter")
```

## PTY Dialog Handling (CRITICAL)

### Dialog 1: Workspace Trust (first run in a directory)
Press Enter — default "Yes, I trust" is correct.

### Dialog 2: Bypass Permissions Warning (`--dangerously-skip-permissions`)
Default is "No, exit" — WRONG. Must navigate Down then Enter:
```bash
tmux send-keys -t <session> Down && sleep 0.3 && tmux send-keys -t <session> Enter
```

## Complete CLI Flags Reference

### Session & Environment
| Flag | Effect |
|------|--------|
| `-p, --print` | Non-interactive one-shot mode |
| `-c, --continue` | Resume most recent conversation |
| `-r, --resume <id>` | Resume specific session |
| `--fork-session` | New session ID while keeping history |
| `-w, --worktree [name]` | Isolated git worktree at `.claude/worktrees/<name>` |
| `--tmux` | Create tmux session for the worktree |
| `--from-pr [number]` | Resume session linked to a GitHub PR |

### Model & Performance
| Flag | Effect |
|------|--------|
| `--model <alias>` | `sonnet`, `opus`, `haiku`, or full name |
| `--effort <level>` | `low`, `medium`, `high`, `max`, `auto` |
| `--max-turns <n>` | Limit agentic loops (print mode only) |
| `--max-budget-usd <n>` | Cap API spend (min ~$0.05) |
| `--fallback-model <model>` | Auto-fallback on overload (print mode only) |

### Permission & Safety
| Flag | Effect |
|------|--------|
| `--dangerously-skip-permissions` | Auto-approve ALL tool use |
| `--permission-mode <mode>` | `default`, `acceptEdits`, `plan`, `auto`, `bypassPermissions` |
| `--allowedTools <tools...>` | Whitelist specific tools |
| `--disallowedTools <tools...>` | Blacklist specific tools |

### Output & Input
| Flag | Effect |
|------|--------|
| `--output-format <fmt>` | `text`, `json`, `stream-json` |
| `--json-schema <schema>` | Force structured JSON output |
| `--verbose` | Full turn-by-turn output |
| `--bare` | Skip hooks, plugins, MCP, OAuth (fastest) |

## Interactive Slash Commands

| Command | Purpose |
|---------|---------|
| `/compact [focus]` | Compress context; CLAUDE.md survives |
| `/context` | Visualize context usage |
| `/review` | Request code review |
| `/security-review` | Security analysis |
| `/plan [desc]` | Enter plan mode |
| `/model [model]` | Switch model mid-session |
| `/effort [level]` | Set reasoning effort |
| `/memory` | Edit CLAUDE.md |

**Tip:** Use "ultrathink" in a prompt for maximum reasoning on a single turn.

## Hooks — Automation on Events

Configure in `.claude/settings.json` or `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PostToolUse": [{"matcher": "Write(*.py)", "hooks": [{"type": "command", "command": "ruff check --fix $CLAUDE_FILE_PATHS"}]}],
    "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "if echo \"$CLAUDE_TOOL_INPUT\" | grep -q 'rm -rf'; then echo 'Blocked!' && exit 2; fi"}]}]
  }
}
```

All 8 hook types: `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Notification`, `Stop`, `SubagentStop`, `PreCompact`, `SessionStart`.

## Context Window Health

- **< 70%** — Normal
- **70-85%** — Precision drops; consider `/compact`
- **> 85%** — Hallucination risk; use `/compact` or `/clear`

## Environment Variables

| Variable | Effect |
|----------|--------|
| `ANTHROPIC_API_KEY` | API key auth |
| `CLAUDE_CODE_EFFORT_LEVEL` | Default effort |
| `MAX_THINKING_TOKENS` | Cap thinking tokens |
| `MAX_MCP_OUTPUT_TOKENS` | Cap MCP server output |

## Pitfalls

1. Interactive mode REQUIRES tmux for `capture-pane`/`send-keys` orchestration
2. `--dangerously-skip-permissions` dialog defaults to "No, exit" — must send Down + Enter
3. `--max-budget-usd` minimum is ~$0.05 (cache creation cost)
4. `--max-turns` is print-mode only
5. Session resumption requires same working directory
6. Always clean up tmux: `tmux kill-session -t <name>`
7. Context degradation is real above 70% — monitor with `/context`
