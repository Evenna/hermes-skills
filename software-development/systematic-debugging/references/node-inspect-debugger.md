# Node.js Inspect Debugger

## Overview

When `console.log` isn't enough, drive Node's built-in V8 inspector programmatically from the terminal. Two tools:

- **`node inspect`** — built-in, zero install, CLI REPL. Best for quick poking.
- **CDP via `chrome-remote-interface`** — scriptable; best when you want to automate many breakpoints or debug non-interactively from an agent loop.

**Prefer `node inspect` first.**

## When to Use

- A Node test fails and you need to see intermediate state
- ui-tui crashes or behaves wrong and you want to inspect React/Ink state pre-render
- tui_gateway child processes (`_SlashWorker`, PTY bridge workers) misbehave
- You need to inspect a value in a closure `console.log` can't reach without patching

## Quick Reference: `node inspect` REPL

```bash
node inspect path/to/script.js
# or with tsx
node --inspect-brk $(which tsx) path/to/script.ts
```

| Command | Action |
|---|---|
| `c` / `cont` | continue |
| `n` / `next` | step over |
| `s` / `step` | step into |
| `o` / `out` | step out |
| `sb('file.js', 42)` | set breakpoint at file.js:42 |
| `sb('functionName')` | break when function is called |
| `cb('file.js', 42)` | clear breakpoint |
| `bt` | backtrace (call stack) |
| `list(5)` | show 5 lines of source around current position |
| `repl` | drop into REPL in current scope (Ctrl+C to exit) |
| `exec expr` | evaluate expression once |
| `.exit` | quit debugger |

**In `repl` sub-mode:** type any JS expression, including access to locals/closure variables.

## Attaching to a Running Process

```bash
# Enable inspector on existing process
kill -SIGUSR1 <pid>

# Attach
node inspect -p <pid>
# or by URL
node inspect ws://127.0.0.1:9229/<uuid>
```

Start with inspector from the beginning:
```bash
node --inspect-brk script.js       # pause on first line
node --inspect=0.0.0.0:9230 script.js   # custom host:port
```

For TypeScript via tsx:
```bash
node --inspect-brk --import tsx script.ts
```

## Programmatic CDP

```bash
npm i -g chrome-remote-interface
node --inspect-brk=9229 target.js &
```

Driver script (`/tmp/cdp-debug.js`):
```javascript
const CDP = require('chrome-remote-interface');
(async () => {
  const client = await CDP({ port: 9229 });
  const { Debugger, Runtime } = client;

  Debugger.paused(async ({ callFrames, reason }) => {
    const top = callFrames[0];
    console.log(`PAUSED: ${reason} @ ${top.url}:${top.location.lineNumber + 1}`);
    for (const scope of top.scopeChain) {
      if (scope.type === 'local' || scope.type === 'closure') {
        const { result } = await Runtime.getProperties({ objectId: scope.object.objectId, ownProperties: true });
        for (const p of result) console.log(`  ${scope.type}.${p.name} =`, p.value?.value ?? p.value?.description);
      }
    }
    await Debugger.resume();
  });

  await Runtime.enable();
  await Debugger.enable();
  await Debugger.setBreakpointByUrl({ urlRegex: '.*app\\.tsx$', lineNumber: 119, columnNumber: 0 });
  await Runtime.runIfWaitingForDebugger();
})();
```

Hermes note: install `chrome-remote-interface` to a throwaway dir to avoid dirtying the project:
```bash
mkdir -p /tmp/cdp-tools && cd /tmp/cdp-tools && npm i chrome-remote-interface
NODE_PATH=/tmp/cdp-tools/node_modules node /tmp/cdp-debug.js
```

## Debugging Hermes ui-tui

### Single Ink component
```bash
cd /home/bb/hermes-agent/ui-tui
npm run build
node --inspect-brk dist/entry.js
# In another terminal:
node inspect -p <node pid>
```

### Running `hermes --tui`
```bash
hermes --tui &
TUI_PID=$(pgrep -f 'ui-tui/dist/entry' | head -1)
kill -SIGUSR1 "$TUI_PID"
curl -s http://127.0.0.1:9229/json/list | jq -r '.[0].webSocketDebuggerUrl'
node inspect ws://127.0.0.1:9229/<uuid>
```

### Vitest tests under debugger
```bash
node --inspect-brk ./node_modules/vitest/vitest.mjs run --no-file-parallelism src/app/foo.test.tsx
```
Use `--no-file-parallelism` so only one worker exists.

## Heap Snapshots & CPU Profiles (Non-interactive)

```javascript
// CPU profile for 5 seconds
await client.Profiler.enable();
await client.Profiler.start();
await new Promise(r => setTimeout(r, 5000));
const { profile } = await client.Profiler.stop();
require('fs').writeFileSync('/tmp/cpu.cpuprofile', JSON.stringify(profile));

// Heap snapshot
const chunks = [];
client.HeapProfiler.addHeapSnapshotChunk(({ chunk }) => chunks.push(chunk));
await client.HeapProfiler.takeHeapSnapshot({ reportProgress: false });
require('fs').writeFileSync('/tmp/heap.heapsnapshot', chunks.join(''));
```

## Common Pitfalls

1. **Wrong line numbers in TS source.** Breakpoints hit emitted JS, not `.ts`. Either break in `dist/*.js`, or enable sourcemaps with `--enable-source-maps` (CDP only; `node inspect` CLI doesn't follow sourcemaps).
2. **`--inspect` vs `--inspect-brk`.** `--inspect` starts inspector but doesn't pause; script races past your breakpoint. Use `--inspect-brk` when setting breakpoints before any code runs.
3. **Port collisions.** Default is `9229`. Pass `--inspect=0` for random port.
4. **Child processes.** `--inspect` on parent does NOT inspect children. Use `NODE_OPTIONS='--inspect-brk'` to propagate.
5. **Background kills.** If you Ctrl+C out of `node inspect` while paused, target stays paused. `kill` it explicitly.
6. **Running `node inspect` through an agent terminal.** Use `terminal(pty=true)` or `background=true` + `process(action='submit')`. Non-PTY foreground works for one-shot commands but not interactive stepping.
7. **Security.** Always bind to `127.0.0.1` (the default); never `0.0.0.0:9229` in non-isolated networks.

## One-Shot Recipes

**"Why is this variable undefined at line X?"**
```bash
node --inspect-brk script.js &
node inspect -p $!
# debug> sb('script.js', X)
# debug> cont
# debug> repl
# > myVariable
```

**"What's the call path into this function?"**
```
debug> sb('suspectFn')
debug> cont
debug> bt
```

**"This async chain hangs — where?"**
```
# Start with --inspect (no -brk), let it run to the hang, then:
debug> pause
debug> bt
```
