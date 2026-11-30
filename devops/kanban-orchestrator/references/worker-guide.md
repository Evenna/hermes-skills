# Kanban Worker — Pitfalls and Examples

> The **lifecycle** (6 steps: orient → work → heartbeat → block/complete) is auto-injected into every worker's system prompt as `KANBAN_GUIDANCE`. This reference covers deeper detail: good handoff shapes, retry diagnostics, edge cases.

## Workspace handling

| Kind | What it is | How to work |
|---|---|---|
| `scratch` | Fresh tmp dir, yours alone | Read/write freely; GC'd when archived. |
| `dir:<path>` | Shared persistent directory | Treat as long-lived state. |
| `worktree` | Git worktree at the resolved path | If `.git` missing, run `git worktree add <path> ${HERMES_KANBAN_BRANCH:-wt/$HERMES_KANBAN_TASK}` from main repo. |

## Tenant isolation

If `$HERMES_TENANT` is set, prefix memory entries with the tenant:
- **Good:** `business-a: Acme is our biggest customer`
- **Bad:** `Acme is our biggest customer`

## Good summary + metadata shapes

**Coding task (blocking for review):**
```python
import json
kanban_comment(
    body="review-required handoff:\n" + json.dumps({
        "changed_files": ["rate_limiter.py", "tests/test_rate_limiter.py"],
        "tests_run": 14, "tests_passed": 14,
        "decisions": ["user_id primary, IP fallback for unauthenticated requests"],
    }, indent=2),
)
kanban_block(
    reason="review-required: rate limiter shipped, 14/14 pass — needs eyes on the user_id/IP fallback choice",
)
```

Use `kanban_complete` only when terminal (typo fix, docs change, research artifact). For code-changing tasks, block with `review-required:` prefix.

**Research task:**
```python
kanban_complete(
    summary="3 libraries reviewed; vLLM wins on throughput, SGLang on latency, TRT-LLM on memory",
    metadata={"recommendation": "vLLM", "benchmarks": {"vllm": 1.0, "sglang": 0.87, "trtllm": 0.72}},
)
```

**Review task:**
```python
kanban_complete(
    summary="reviewed PR #123; 2 blocking issues (SQL injection in /search, missing CSRF on /settings)",
    metadata={"pr_number": 123, "approved": False,
               "findings": [{"severity": "critical", "file": "api/search.py", "line": 42, "issue": "raw SQL concat"}]},
)
```

## Claiming cards you created (`created_cards`)

```python
# GOOD — capture return value, then claim
c1 = kanban_create(title="remediate SQL injection", assignee="security-worker")
kanban_complete(summary="Review done.", created_cards=[c1["task_id"]])

# BAD — phantom ids → gate rejects and logs
kanban_complete(summary="Created t_a1b2c3d4", created_cards=["t_a1b2c3d4"])
```

Only list ids from successful `kanban_create` return values. Never invent ids.

## Block reasons that get answered fast

```python
kanban_comment(body="Full context: IPs behind NAT causes false positives...")
kanban_block(reason="Rate limit key choice: IP (simple, NAT-unsafe) or user_id (requires auth)?")
```

## Heartbeats worth sending

Good: `"epoch 12/50, loss 0.31"`, `"scanned 1.2M/2.4M rows"`.  
Bad: `"still working"`, empty notes, sub-second intervals.

## Retry diagnostics (`kanban_show` shows previous runs)

- `timed_out` → chunk the work or reduce scope
- `crashed` → reduce memory footprint
- `spawn_failed` + error → profile config issue; `kanban_block` for human
- `blocked` → check the comment thread for the unblock response
- `reclaimed` + archived → you probably shouldn't be running; check status

## Notification routing

```yaml
# ~/.hermes/config.yaml
notification_sources: ['*']                    # accept from all profiles
notification_sources: ['default', 'my-worker'] # restrict to named profiles
```

## DO NOT

- Call `delegate_task` as a substitute for `kanban_create` — different lifecycles
- Call `clarify` — you're headless; use `kanban_comment` + `kanban_block` instead
- Modify files outside `$HERMES_KANBAN_WORKSPACE` unless explicitly asked
- Create follow-up tasks assigned to yourself
- Complete a task you didn't actually finish — block it

## Pitfalls

- **Task state can change between dispatch and startup** — always `kanban_show` first
- **Workspace may have stale artifacts** — read the comment thread
- **Don't rely on CLI in containerized backends** — use `kanban_*` tools, not `hermes kanban` CLI
- **`delegate_task` vs `kanban_create`** — former is intra-run reasoning; latter is cross-agent handoff

## CLI equivalents (for human operators)

```bash
hermes kanban show <id> --json
hermes kanban complete <id> --summary "..." --metadata '{...}'
hermes kanban block <id> "reason"
hermes kanban create "title" --assignee <profile> [--parent <id>]
```
