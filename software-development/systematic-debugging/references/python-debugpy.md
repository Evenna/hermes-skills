# Python Debugger (pdb + debugpy)

## Overview

Three tools, picked by situation:

| Tool | When |
|---|---|
| **`breakpoint()` + pdb** | Local, interactive, simplest. Add `breakpoint()` in source, run normally, get a REPL at that line. |
| **`python -m pdb`** | Launch an existing script under pdb with no source edits. |
| **`debugpy`** | Remote / headless / "attach to already-running process." Talks DAP; works for long-lived processes (gateway, daemon, PTY children). |

**Start with `breakpoint()`.** It's the cheapest thing that works.

## When to Use

- A test fails and the traceback doesn't reveal why a value is wrong
- You need to step through a function and watch a collection mutate
- A long-running process (hermes gateway, tui_gateway) misbehaves and can't be restarted
- Post-mortem: exception fired in prod-ish code and you want to inspect locals at crash site
- A subprocess / child (`_SlashWorker`, PTY bridge worker) is the actual bug site

## pdb Quick Reference

| Command | Action |
|---|---|
| `n` | next line (step over) |
| `s` | step into |
| `r` | return from current function |
| `c` | continue |
| `unt N` | continue until line N |
| `j N` | jump to line N (same function) |
| `l` / `ll` | list source / full function |
| `w` | where (stack trace) |
| `u` / `d` | up / down in stack |
| `a` | print args of current function |
| `p expr` / `pp expr` | print / pretty-print expression |
| `display expr` | auto-print expr on every stop |
| `b file:line` | set breakpoint |
| `b func` | break on function entry |
| `b file:line, cond` | conditional breakpoint |
| `cl N` | clear breakpoint N |
| `!stmt` | execute arbitrary Python |
| `interact` | drop into full Python REPL in current scope (Ctrl+D to exit) |
| `q` | quit |

## Recipe 1: Local breakpoint

```python
def compute(x, y):
    result = some_helper(x)
    breakpoint()           # drops into pdb here
    return result + y
```

Remove before committing:
```bash
rg -n 'breakpoint\(\)' --type py
```

## Recipe 2: Launch a script under pdb

```bash
python -m pdb path/to/script.py arg1 arg2
(Pdb) b path/to/script.py:42
(Pdb) c
```

## Recipe 3: Debug a pytest test

```bash
# Drop to pdb on failure:
scripts/run_tests.sh tests/path/to/test_file.py::test_name --pdb

# Drop to pdb at START of test:
scripts/run_tests.sh tests/path/to/test_file.py::test_name --trace
```

**Critical:** `scripts/run_tests.sh` uses xdist (`-n 4`) by default — pdb does NOT work under xdist. Add `-p no:xdist`:
```bash
scripts/run_tests.sh tests/foo_test.py::test_bar --pdb -p no:xdist
# or
source .venv/bin/activate && python -m pytest tests/foo_test.py::test_bar --pdb
```

## Recipe 4: Post-mortem on any exception

```python
import pdb, sys
try:
    run_the_thing()
except Exception:
    pdb.post_mortem(sys.exc_info()[2])
```

Or wrap whole script:
```bash
python -m pdb -c continue script.py
# On crash, pdb catches it — you're in the frame of the exception
```

## Recipe 5: Remote debug with debugpy (attach to running process)

```bash
source /home/bb/hermes-agent/.venv/bin/activate
pip install debugpy
```

**Pattern A: Process waits for debugger at launch**
```python
import debugpy
debugpy.listen(("127.0.0.1", 5678))
print("debugpy listening on 5678, waiting for client...", flush=True)
debugpy.wait_for_client()
debugpy.breakpoint()       # optional: pause immediately once attached
```

**Pattern B: No source edit — launch with `-m debugpy`**
```bash
python -m debugpy --listen 127.0.0.1:5678 --wait-for-client your_script.py arg1
```

**Pattern C: Attach to an already-running PID**
```bash
python -m debugpy --listen 127.0.0.1:5678 --pid <pid>
```

If blocked by ptrace restrictions:
```bash
echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope
```

**Option — use `remote-pdb` instead (cleanest for agent terminals):**
```bash
pip install remote-pdb
```
```python
from remote_pdb import set_trace
set_trace(host="127.0.0.1", port=4444)   # blocks until connection
```
```bash
nc 127.0.0.1 4444    # get a (Pdb) prompt
```

## Debugging Hermes-specific Processes

### Tests
See Recipe 3. Always add `-p no:xdist` or run single tests without xdist.

### `tui_gateway` subprocess
```python
# tui_gateway/server.py near the top of serve()
import debugpy
debugpy.listen(("127.0.0.1", 5678))
debugpy.wait_for_client()
```
Start `hermes --tui` — TUI appears frozen (backend is waiting). Attach client; execution resumes on `continue`.

### `_SlashWorker` subprocess
Use `remote-pdb` with `set_trace()` inside the worker's `exec` path. The worker is persistent — first trigger blocks until you connect; subsequent slash commands pass through normally.

### Gateway (`gateway/run.py`)
Long-lived. Use `remote-pdb` at a handler, or `debugpy` with `--wait-for-client` if restarting the gateway anyway.

## Common Pitfalls

1. **pdb under pytest-xdist silently does nothing.** Test just hangs. Always use `-p no:xdist` or `-n 0`.
2. **`breakpoint()` in CI / non-TTY contexts hangs the process.** Never commit it.
3. **`PYTHONBREAKPOINT=0`** disables all `breakpoint()` calls. Check env if breakpoint isn't hitting: `echo $PYTHONBREAKPOINT`
4. **`debugpy.listen` only blocks if you also call `wait_for_client()`.** Without it, first breakpoint may fire before client is attached.
5. **Attach to PID fails on hardened kernels.** `ptrace_scope=1` (Ubuntu default) allows only same-user ptrace of children. Workaround: `echo 0 > /proc/sys/kernel/yama/ptrace_scope` (needs root).
6. **Threads.** `pdb` only debugs the current thread. For multithreaded code, use `debugpy` (thread-aware DAP).
7. **asyncio.** `pdb` works in coroutines but `await` inside pdb requires Python 3.13+ or use `interact` mode.
8. **`scripts/run_tests.sh` strips credentials and sets `HOME=<tmpdir>`.** Debug with raw `pytest` first to repro, then re-confirm under wrapper.
9. **Forking / multiprocessing.** pdb does not follow forks. Each child needs its own `breakpoint()` or `set_trace()`.

## Verification Checklist

- [ ] After `pip install debugpy`: `python -c "import debugpy; print(debugpy.__version__)"`
- [ ] For remote debug: `ss -tlnp | grep 5678`
- [ ] First breakpoint actually hits (not under xdist, not `PYTHONBREAKPOINT=0`)
- [ ] `w` shows expected call stack
- [ ] Post-debug cleanup: `rg -n 'breakpoint\(\)|set_trace\(|debugpy\.listen' --type py`
