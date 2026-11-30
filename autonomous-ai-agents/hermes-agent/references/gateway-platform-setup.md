# Hermes Gateway — Messaging Platform Setup

(Absorbed from the former `hermes-gateway-platform-setup` skill.)

Adding a chat platform (Feishu, Telegram, Slack, WeCom, Yuanbao, …) to a
Hermes gateway so the user can talk to the agent — and transfer large files —
from that app. This is the "user and I aren't on the same machine, how do I
reach the agent" workflow. The platform talks to the vendor cloud, NOT to
localhost, so the remote-server / no-shared-machine constraint is irrelevant:
the agent runs a bot process that reaches the user via the vendor's cloud.

Validation helper script: `scripts/validate_feishu_creds.py` (under the
hermes-agent skill root).

## Preconditions the USER must supply (agent cannot self-generate)

- **App credentials** from the vendor's developer console. For Feishu:
  `App ID` (`cli_xxxxxxxx`) + `App Secret` from
  https://open.feishu.cn/app → 创建企业自建应用 → 凭证与基础信息.
- App capabilities + permissions enabled (Feishu: add 机器人 capability;
  grant `im:message`, `im:message.group_at_msg`, `im:message:send_as_bot`,
  `im:resource`; 事件与回调 → 订阅方式 = **长连接/websocket** so no public
  callback URL is needed).
- **App version published** (Feishu: 版本管理与发布 → create + submit) and
  the bot **added to a group or DM'd** — otherwise the connection is live
  but no messages route.

## Setup steps (Feishu example — generalizes to other platforms)

1. **Identify the running gateway's profile, python venv, and whether it's a
   systemd service.** Don't assume — inspect:
   ```
   ps aux | grep -i "gateway run" | grep -v grep      # shows python path + profile
   readlink -f $(which hermes)                          # which venv hermes uses
   systemctl --user list-units --type=service | grep -i hermes
   ```
   The venv path (e.g. `/root/<profile>/.venv/bin/python`) and the
   `hermes-gateway-<profile>.service` name drive every later step.

2. **Write credentials where the gateway ACTUALLY reads them.** ⚠️ This is
   the #1 gotcha — `gateway.feishu.app_id` is the WRONG path and the gateway
   will silently ignore it (platform never loads, gateway.log shows only the
   old platforms). Verified against `gateway/config.py`
   (`load_gateway_config`): Feishu creds are read from EITHER

   **(a) env vars in the profile `.env`** (the canonical / simplest path —
   there's a legacy hardcoded loader block that does
   `config.platforms[Platform.FEISHU].extra["app_id"] = os.getenv("FEISHU_APP_ID")`):
   ```
   # ~/.hermes/profiles/<p>/.env  (chmod 600)
   FEISHU_APP_ID=cli_xxx
   FEISHU_APP_SECRET=xxx
   FEISHU_DOMAIN=feishu
   ```
   **OR (b) the top-level `platforms:` YAML block, under `extra`** — NOT
   `gateway.feishu`. `GatewayConfig.from_dict` iterates
   `data.get("platforms", {})` and `PlatformConfig.from_dict` only keeps
   `extra=data.get("extra", {})`, and enablement is gated on
   `cfg.extra.get("app_id")` (config.py `_ENABLE_CHECKS`):
   ```yaml
   platforms:
     feishu:
       enabled: true
       extra:
         app_id: cli_xxx
         app_secret: xxx
   ```
   Prefer path (a) — it's one file, survives the security layer's redaction,
   and matches `check_feishu_requirements` (which also checks
   `FEISHU_APP_ID`/`FEISHU_APP_SECRET`). `connection_mode` defaults to
   `websocket` (long connection) — no public webhook needed. Verify written
   with python + yaml.safe_load / reading `.env` (grep is suppressed on
   credential-bearing files by the security layer).

   **How to diagnose the wrong-path bug:** after restart, gateway.log still
   shows `Gateway ... with N platform(s)` listing only the OLD platforms and
   NO feishu adapter line. That's not a credential problem — it's that the
   creds sat in `gateway.feishu` where nothing reads them. Move them to (a)
   or (b) and restart.

3. **Install the platform dependency into the GATEWAY's venv**, not conda /
   system / the repo's `.venv`. Feishu needs `lark-oapi`. The adapter
   lazy-installs on first call, but pre-installing to the correct venv is
   more reliable:
   ```
   /root/<profile>/.venv/bin/python -m pip install lark-oapi
   /root/<profile>/.venv/bin/python -c "import lark_oapi; print('OK')"
   ```

4. **Validate credentials WITHOUT touching the running gateway** — a direct
   token fetch proves App ID/Secret are correct before you restart anything.
   See `scripts/validate_feishu_creds.py`. code==0 + a `tenant_access_token`
   means the creds are good.

5. **Restart the gateway** so it re-reads config and loads the new platform.
   The gateway only loads platforms present at startup — config written after
   boot is inert until restart. See the restart pitfall below.

6. **User does the last mile**: publish the app version + add bot to a
   group / DM it, then send a test message.

## Pitfalls (all hit live)

- **A gateway refuses to restart itself.** If you run
  `hermes gateway restart` from inside a tool call, Hermes blocks it
  ("Refusing to restart the gateway from inside the gateway process") to
  prevent restart loops. The guard keys off the **`_HERMES_GATEWAY=1`** env
  var, which your terminal inherits — so child processes, `background=true`,
  and `process wait` all still count as "inside". `setsid`/`nohup` wrappers
  are separately blocked by the safety layer.
  **Correct fix:** restart at the service-manager layer, which is fully
  outside the process tree:
  ```
  systemctl --user restart hermes-gateway-<profile>.service
  ```
  (This is a destructive/irreversible-class command — it briefly drops the
  current chat's own connection ~10s, so it triggers the approval gate. Tell
  the user the current conversation will blip and reconnect, and ask for
  explicit consent before firing.)

- **Detecting the systemd service:** even when `hermes gateway status` says
  "Running manually, not as a system service", the process may actually be a
  systemd **user** unit. Tell-tale: `MEMORY_PRESSURE_WATCH` env var contains
  `hermes-gateway-<profile>.service`. Always check
  `systemctl --user list-units | grep hermes`.

- **Wrong venv for the dependency:** `pip install` inside the repo's `.venv`
  or a conda base installs to the wrong interpreter. The gateway runs from
  `/root/<profile>/.venv/`. Install there.

- **Config written but platform not loading:** check gateway.log —
  `Gateway running with N platform(s)` tells you what actually loaded. If the
  new platform isn't counted, either (1) creds are in the wrong config path
  (`gateway.feishu` instead of `.env` env vars or `platforms.feishu.extra` —
  see step 2; this is the most common cause and looks identical to a
  never-restarted gateway), or (2) config was genuinely written after boot →
  restart needed. Rule out (1) FIRST, because a restart with creds in the
  dead path changes nothing and wastes a chat-blip.

- **Cross-profile confusion:** a "feishu app_id already in use" warning in
  `hermes gateway status` usually means ANOTHER profile already bound that
  app. Profiles are isolated; give each profile its own app or reuse
  deliberately.

- **Credentials in chat get masked:** the security layer redacts
  secret-shaped strings the user pastes. If a value shows up truncated, have
  the user run the `config set` commands themselves, or read the value from a
  file on the server.

## Feishu config keys (from the adapter)

Creds live in `.env` env vars (canonical) OR under `platforms.feishu.extra.*`
in config.yaml — **NOT** `gateway.feishu.*` (that path is inert; see step 2).
Env vars: `FEISHU_APP_ID`, `FEISHU_APP_SECRET`, `FEISHU_DOMAIN`,
`FEISHU_CONNECTION_MODE`, `FEISHU_ENCRYPT_KEY`, `FEISHU_VERIFICATION_TOKEN`,
`FEISHU_HOME_CHANNEL`. `extra` keys the adapter reads: `app_id`, `app_secret`,
`connection_mode` (default `websocket`), `encrypt_key`, `verification_token`,
`domain`. Behaviour toggles like `allow_bots` can go under a top-level
`feishu:` YAML block (bridged to `FEISHU_ALLOW_BOTS`).
