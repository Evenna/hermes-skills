# Codex CLI — Hermes Orchestration Reference

Delegate coding tasks to [Codex](https://github.com/openai/codex) (OpenAI's autonomous coding agent CLI).

## Prerequisites

- Install: `npm install -g @openai/codex`
- Auth: `OPENAI_API_KEY` or Codex OAuth (`~/.codex/auth.json` after `hermes auth add openai-codex`)
- **Must run inside a git repository** — create one with `mktemp -d && git init` for scratch work
- Use `pty=true` in terminal calls — Codex is an interactive terminal app

## One-Shot Tasks

```bash
terminal(command="codex exec 'Add dark mode toggle to settings'", workdir="~/project", pty=true)

# Scratch work (no existing repo)
terminal(command="cd $(mktemp -d) && git init && codex exec 'Build a snake game in Python'", pty=true)
```

## Background Mode (Long Tasks)

```bash
terminal(command="codex exec --full-auto 'Refactor the auth module'", workdir="~/project", background=true, pty=true)
# Returns session_id

process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")
process(action="submit", session_id="<id>", data="yes")   # answer Codex prompts
process(action="kill", session_id="<id>")
```

## Key Flags

| Flag | Effect |
|------|--------|
| `exec "prompt"` | One-shot execution, exits when done |
| `--full-auto` | Sandboxed, auto-approves file changes |
| `--yolo` | No sandbox, no approvals (fastest) |

## Parallel Issue Fixing with Worktrees

```bash
git worktree add -b fix/issue-78 /tmp/issue-78 main
git worktree add -b fix/issue-99 /tmp/issue-99 main

terminal(command="codex --yolo exec 'Fix issue #78. Commit when done.'", workdir="/tmp/issue-78", background=true, pty=true)
terminal(command="codex --yolo exec 'Fix issue #99. Commit when done.'", workdir="/tmp/issue-99", background=true, pty=true)

# After completion
cd /tmp/issue-78 && git push -u origin fix/issue-78
gh pr create --repo user/repo --head fix/issue-78 --title 'fix: ...'
git worktree remove /tmp/issue-78
```

## Rules

1. Always use `pty=true` — Codex hangs without a PTY
2. Git repo required — use `mktemp -d && git init` for scratch
3. Use `exec` for one-shots; background for long tasks
4. `--full-auto` for building; `--yolo` for fastest (no safety)
5. Parallel runs are fine — use separate worktrees to avoid collisions
