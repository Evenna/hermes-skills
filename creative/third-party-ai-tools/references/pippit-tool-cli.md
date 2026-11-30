# pippit-tool-cli standalone binary

Installed via `npx @pippit-dev/cli@latest install`. This is the Pippit/小云雀
(ByteDance CapCut overseas) AI creative agent CLI. The binary lands at:

```
/root/.nvm/versions/node/v23.8.0/bin/pippit-tool-cli
```

Add node's bin dir to PATH first or call the full path. Version 1.0.18 observed
(2026-08). It also installs bundled agent skills into `~/.agents/skills/`
(`xyq-skill`, `xyq-short-drama-skill`) and symlinks them into Hermes.

## Subcommands (v1.0.18)

```
pippit-tool-cli generate-image      # generate an image (nest agent)
pippit-tool-cli generate-video      # generate a video (video part agent)
pippit-tool-cli short-drama         # short-drama generation workflows
pippit-tool-cli query-result        # query a run result, download completed video/image
pippit-tool-cli download-result     # download a generated result URL
pippit-tool-cli get-thread          # get a thread detail
pippit-tool-cli list-thread-file    # list files in a thread
pippit-tool-cli canvas              # create/operate personal novel canvases
pippit-tool-cli erase-video-subtitle   # erase subtitles from one video
pippit-tool-cli video-super-resolution # upscale one video
pippit-tool-cli login               # browser login (小云雀 CLI)
pippit-tool-cli status              # 查看小云雀 CLI 登录状态
pippit-tool-cli logout              # clear local login
pippit-tool-cli update              # update CLI + bundled skills
```

Check any command's flags with `pippit-tool-cli <cmd> --help`.

## Credentials / auth

The CLI reads an Access Key from environment. Credential env var names it
consults: `PIPPIT_ACCESS_KEY`, `PIPPIT_AK`, `PIPPIT_TOKEN`, `PIPPIT_CLI_TOKEN`
(and logs them into its own config). The access key looks like `ak-…`.

Set it before each invocation:

```bash
export PATH="/root/.nvm/versions/node/v23.8.0/bin:$PATH"
export PIPPIT_ACCESS_KEY="$(cat /root/.pippit_key)"
export PIPPIT_AK="$PIPPIT_ACCESS_KEY"
```

`pippit-tool-cli status` should then return `{"logged_in":true,"source":"environment"}`.

`source:"environment"` means it picked the key up from env; `source:"file"` means
the CLI's own stored login. `login` does a browser OAuth flow — not usable
headless on a GPU-less server, so prefer an access key.

## generate-image flags

```bash
pippit-tool-cli generate-image \
  --model seedream_4 \            # seedream_5.0_pro, seedream_5.0, seedream_4.3,
                                  # nova2, seedream_4.5, seedream_4.1, seedream_4
  --prompt "…" \
  --ratio 6 \                     # 0=auto/原始, 2=16:9, 13=21:9电影, 3=9:16竖,
                                  # 4=4:3, 5=3:4, 6=1:1
  --resolution 2K \               # only seedream_5.0_pro: 1K/2K/4K
  --generate-image-count 1 \
  --image ./ref.png               # local reference image(s), repeatable
```

`--image` accepts a local file path; repeat for multiple reference images.

## Polling result: query-result + the completion-detection trap

```bash
pippit-tool-cli query-result --thread-id T --run-id R --download-dir /root/pippit_img
```

**⚠️ Trap (verified 2026-08-31):** the `query-result` JSON returns `error_message`
as the **empty string `""` even when `completed` is `false`**. So you **cannot**
detect completion by `grep error_message` or by `grep output_path` — both are
present/empty in the FIRST poll. `grep error_message` on the first `completed:false`
frame will spuriously "succeed" and break your loop before the file is written.

**Correct check:** parse the JSON and test `completed == true`. On success the
`images[].output_path` field is a local path the CLI already wrote to
`--download-dir`. Poll every ~15–20s; image gen typically completes ~20s.

### Working recipe (verified 2026-08-31)
```bash
export PATH="/root/.nvm/versions/node/v23.8.0/bin:$PATH"
export PIPPIT_ACCESS_KEY="$(cat /root/.pippit_key)"
export PIPPIT_AK="$PIPPIT_ACCESS_KEY"

pippit-tool-cli generate-image --prompt "蜡笔小新在森林里" --model seedream_4 --ratio 6
# → thread-id T, run-id R
pippit-tool-cli query-result --thread-id T --run-id R --download-dir /root/pippit_img
# → poll until completed:true; seedream_4 + ratio 6 → 2048×2048 jpeg in ~20s
```

## Verbose API intent and the `Ak已过期` error

The pipeline confirmation flow: submit → CLI calls Pippit backend → response.
A clean, specific error means **the connection and auth format are correct**, and
only the key is stale/hands-off.

Observed failure (2026-08-31):

```
generate-image 请求返回失败: ret=2 errmsg=Ak已过期,请更换 log_id=…
```

Meaning: request reached the server, key was recognized as a valid-format AK but
**has expired**. This is NOT a broken tool — the CLI, network path, and auth
handshake all work. The fix is simply a fresh Access Key from the Pippit console.
Do NOT re-install, re-trace networking, or conclude the tool is broken on this
error. Ask the user for a new key.

Also note the converse pitfall: `status` reporting `logged_in:true` is **not**
proof the key is valid — it may just mean a key was found in env. Only an actual
generation call (or the `exchange key` command) confirms liveness.

## Where to write the key

Store key out of the chat transcript: `printf '%s' 'ak-…' > /root/.pippit_key`
(chmod 600). Note there is no newline in that file, so reading it back with
`$(cat …)` inside a shell string is fine, but a direct `cat` will paste with no
trailing newline. Prefix with `||true` or quote carefully if safe-path joins
occur.

## Security note

If the user pastes an access key into chat, warn them it's now in the
transcript and recommend rotating (revoke/recreate) it in the console after
the session. Do not echo the key back verbatim in replies.
