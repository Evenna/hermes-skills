# Debugging Hermes TUI Slash Commands

## Overview

Hermes slash commands span three layers — Python command registry, tui_gateway JSON-RPC bridge, and the Ink/TypeScript frontend. When a command misbehaves (missing from autocomplete, works in CLI but not TUI, config persists but UI doesn't update), the bug is almost always one layer being out of sync with another.

## Architecture

```
Python backend (hermes_cli/commands.py)     <- canonical COMMAND_REGISTRY
       │
       ▼
TUI gateway (tui_gateway/server.py)         <- slash.exec / command.dispatch
       │
       ▼
TUI frontend (ui-tui/src/app/slash/)        <- local handlers + fallthrough
```

`COMMAND_REGISTRY` is the source of truth for: CLI dispatch, gateway help, Telegram BotCommand menu, Slack subcommand map, and autocomplete data shipped to Ink.

## When to Use

- A slash command exists in one part but doesn't work fully
- A command needs to be added to both backend and frontend
- Command autocomplete isn't working for specific commands
- Command behavior is inconsistent between CLI and TUI

## Investigation Steps

1. **Check if command exists in TUI frontend:**
   ```bash
   search_files --pattern "/commandname" --file_glob "*.ts" --path ui-tui/
   search_files --pattern "/commandname" --file_glob "*.tsx" --path ui-tui/
   ```

2. **Examine the TUI command definition:**
   ```bash
   read_file ui-tui/src/app/slash/commands/core.ts
   ```

3. **Check if command exists in Python backend:**
   ```bash
   search_files --pattern "CommandDef" --file_glob "*.py" --path hermes_cli/
   search_files --pattern "commandname" --path hermes_cli/commands.py --context 3
   ```

4. **Examine the gateway implementation:**
   ```bash
   search_files --pattern "complete.slash|slash.exec" --path tui_gateway/
   ```

## Fix: Missing Command Autocomplete

Add a `CommandDef` entry to `COMMAND_REGISTRY` in `hermes_cli/commands.py`:
```python
CommandDef("commandname", "Description of the command", "Session",
           cli_only=True, aliases=("alias",),
           args_hint="[arg1|arg2|arg3]",
           subcommands=("arg1", "arg2", "arg3")),
```

Pick `cli_only` vs gateway availability carefully:
- `cli_only=True` — only in the interactive CLI/TUI
- `gateway_only=True` — only in messaging platforms
- neither — available everywhere
- `gateway_config_gate="display.foo"` — config-gated availability in the gateway

If the command runs server-side, add a handler in `HermesCLI.process_command()` in `cli.py`:
```python
elif canonical == "commandname":
    self._handle_commandname(cmd_original)
```

For gateway-available commands, add a handler in `gateway/run.py`:
```python
if canonical == "commandname":
    return await self._handle_commandname(event)
```

## Debugging Tactics

- **Python side hangs:** use `python-debugpy` reference — `remote-pdb` set at the handler entry is the fastest path
- **Ink side not reacting:** use `node-inspect-debugger` reference — `sb('dist/app.js', <line>)` after `npm run build`
- **Registry mismatch:** compare `COMMAND_REGISTRY` entry against the TUI's local command list side-by-side

## Common Issues

1. **Command shows in TUI but not in autocomplete.** Missing from `COMMAND_REGISTRY`. Autocomplete data ships from Python.
2. **Command shows in autocomplete but doesn't work.** Check handler in `tui_gateway/server.py` and `ui-tui/src/app/createSlashHandler.ts`.
3. **Command behavior differs between CLI and TUI.** Check both `cli.py::process_command` and TUI local handler. Local TUI handlers take precedence.
4. **Command persists config but doesn't apply live.** Update `config.set` AND patch the relevant nanostore state immediately (`patchUiState(...)`).
5. **Gateway dispatch silently ignores the command.** Check `GATEWAY_KNOWN_COMMANDS` includes the canonical name.

## Pitfalls

- Don't forget to set the appropriate category for `CommandDef` (e.g., "Session", "Configuration", "Tools & Skills")
- Make sure aliases are in the `aliases` tuple — all downstream consumers derive from it
- `cli_only=True` commands won't work in gateway/messaging platforms
- After adding live UI state, search every consumer of the old prop and thread new state through all render paths
- TUI detail rendering has at least two paths: live `StreamingAssistant`/`ToolTrail` and transcript/pending `MessageLine` rows
- Rebuild the TUI (`npm --prefix ui-tui run build`) before testing

## Verification

1. Rebuild TUI: `cd /home/bb/hermes-agent && npm --prefix ui-tui run build`
2. Start TUI and test: `hermes --tui`
3. Type `/` and verify command appears in autocomplete with expected description and args hint
4. Execute command and confirm expected behavior, persisted config updates, live UI state reflects change immediately
5. If also gateway-available, test from at least one messaging platform
