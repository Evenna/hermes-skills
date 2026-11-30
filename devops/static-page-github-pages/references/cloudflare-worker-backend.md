# Pages frontend + Cloudflare Worker backend (permanent, free, hides the LLM key)

Use this when a Pages site needs an LLM backend and the temporary setup isn't good enough to publish:
a cloudflared quick tunnel (the URL changes on every restart) plus the company Venus gateway (not meant
for public traffic). This was first done for `space-cook` (`/root/space-cook/worker/`), which mirrors
`backend/server.py`.

## Picking a host (what Evenna was told; check current prices on each vendor's site)
| Host | Verdict |
|---|---|
| Cloudflare Workers | Default pick for a global audience. Free tier is 100k requests/day. Time spent waiting on the LLM fetch is not CPU time. The backend has to be rewritten in JS. **⚠️ The `*.workers.dev` domain is poisoned in mainland China, so a custom domain is needed for users there (see below).** |
| Deno Deploy | Also works. |
| Vercel | Free tier has tight timeouts and bans commercial use. |
| Render | Free, and the Python backend runs almost unchanged, but it sleeps after 15 minutes idle. |
| Tencent Cloud HK lightweight | Tens of RMB/month. Fast from mainland China, no ICP filing needed. |
| Mainland China server | Cheapest, but ICP filing takes 1–2 weeks. |

## Long LLM jobs (1–3 min): stream heartbeats instead of job polling
Workers keep no state between requests, so the Python pattern (async job + `GET /job/<id>` polling)
needs KV or Durable Objects to port. A simpler route is to **stream one response**:
1. Open a `TransformStream()`.
2. Write `' '` to it every 10 seconds with `setInterval`, so proxies don't drop the idle connection.
3. Run the work inside `ctx.waitUntil(...)`.
4. Write the final JSON `{ok:true,result}` or `{ok:false,error}`, then close the stream.

On the client, `JSON.parse((await r.text()).trim())` ignores the leading spaces.

Make the frontend handle both backends:
- If `first.ok===true`, it is the Worker result.
- Otherwise read `first.job` and poll the old server.

Wrap the polling in `try{…}finally{clearInterval(tick)}` so the elapsed-seconds hint always stops.

## Porting the prompts
Don't make the Worker read the skill's markdown at runtime. A small Python build step should
regex-extract the prompt blocks and write them out as
`export const S1=…; U1=…; S2=…; U2=…; SCHEMA=…` in `src/prompts.js` using `json.dumps`. Re-run it
whenever `output-format.md` changes. Port the template replacements one to one, including the
`{remix ? … : ""}` regex replace.

## Config and secrets
- `wrangler.toml`
  - `[vars]` holds `LLM_BASE_URL=https://api.deepseek.com`, `LLM_MODEL`, and
    `ALLOW_ORIGIN="https://evenna.github.io,http://127.0.0.1:8921"`.
  - The CORS check echoes the matching origin back. A whitelist means strangers can't spend her quota.
- **Key**: `npx wrangler secret put LLM_API_KEY`. Never put it in `[vars]` or git.
- **Local dev**: put it in `.dev.vars`, chmod 600, and gitignore `.dev.vars`, `node_modules/` and
  `.wrangler/`.
  - ⚠️ Values in `.dev.vars` must be **double-quoted**. A key containing `#` gets cut off there,
    because `#` starts a comment. The symptom is a 403 from the gateway (`can not find account by
    this secretId`).
  - Diagnose by comparing value lengths between the source env and `.dev.vars` (`awk` by length),
    and look at the key's non-alphanumeric characters with `tr -d 'A-Za-z0-9' | od -c`.
- **Running it locally**:
  `CI=1 npx --yes wrangler dev --port 8787 --ip 127.0.0.1 --var ALLOW_ORIGIN:*`
  - Start it as a background process.
  - Restart it after editing `.dev.vars`.
  - Local dev can call Venus, so you can test end to end before the user has an account.

## What you need from the user to deploy
1. A free account at dash.cloudflare.com (email only, no card).
2. An API token: My Profile → API Tokens → Create Token → **"Edit Cloudflare Workers"** template →
   select her account. This token can deploy and set secrets.
3. Her DeepSeek key.

Ask her to send items 2 and 3 **in a DM, not the public thread**, and to load only a small amount of
credit at first.

Then:
1. `CLOUDFLARE_API_TOKEN=… npx wrangler deploy`
2. `wrangler secret put LLM_API_KEY`
3. Point `api-config.js` at `https://<name>.<sub>.workers.dev`
4. Push, then cook one real pot on the live site before reporting.

Tokens pasted into chat may get scrubbed (see SKILL.md). If the token arrives corrupted, verify it.
- A user token uses `GET https://api.cloudflare.com/client/v4/user/tokens/verify`.
- An **account-owned token** (prefix `cfat_`, created under Manage Account → Account API Tokens) uses
  `GET /client/v4/accounts/<ACCOUNT_ID>/tokens/verify`. She may paste a ready-made curl command that
  already contains the account ID.
- Save the token and account ID to `/root/.cf_token` and `/root/.cf_account` (chmod 600). Then:
  `read -r CLOUDFLARE_API_TOKEN < /root/.cf_token || true; export CLOUDFLARE_API_TOKEN CLOUDFLARE_ACCOUNT_ID=… CI=1; npx --yes wrangler deploy`

### Token form: tell her these fields up front
- **Client IP Address Filtering → leave EMPTY.** She asked "我好像需要你的 address". This server's
  egress IP rotates; three requests came from three different IPs. If the field is filled in, every
  call fails with `code 9109 Cannot use the access token from location: <ip>`, and wrangler shows a
  misleading `Authentication error [10000]`.
  - Fix it by editing the token in place (⋯ → Edit): delete the IP rows and save. The token string
    stays the same, so she doesn't need to resend it.
- **TTL → optional.** Suggest 1–2 weeks so the token expires on its own.
- **Permissions** must include Account → Workers Scripts → Edit. The "Edit Cloudflare Workers"
  template already has it.

### First deploy on a brand-new account: register the workers.dev subdomain
`wrangler deploy` in CI mode fails with `You need to register a workers.dev subdomain`. Register one by
API, no dashboard needed:
`PUT /client/v4/accounts/<ID>/workers/subdomain` with body `{"subdomain":"<name>"}`
- Each account gets only one subdomain. Further PUTs return `10036 Account already has an associated
  subdomain`, so stop after the first `success:true`.
- Then deploy again. The URL is `https://<worker-name>.<subdomain>.workers.dev`.

### ⚠️ `*.workers.dev` is DNS-poisoned in mainland China. Check reachability before switching the frontend.
After the deploy succeeded, this server (in China) could not reach the URL:
- `getent hosts` returned a Facebook IPv6 address (`2a03:2880:…face:b00c…`).
- curl failed with `SSL routines::wrong version number`.
- The browser showed `ERR_SSL_PROTOCOL_ERROR`.

This is GFW poisoning, not a deploy bug. Students on mainland networks without a VPN will likely see
the same thing.
- **Don't** point `api-config.js` at the workers.dev URL until reachability is confirmed. Keep the old
  tunnel backend live.
- Ask her to open `/api/health` **with the VPN off**.
- If it is blocked, there are two options:
  - (a) Buy a cheap domain (tens of RMB/yr), add it to Cloudflare, and bind it to the Worker as a
    Custom Domain or route. This usually works from China, though speed isn't guaranteed.
  - (b) Use Tencent Cloud HK lightweight running the Python backend. This is the most stable option
    for mainland users.
- For audiences in China, mention this risk when recommending Workers in the first place.
- Curl tricks that bypass DNS (DoH lookup + `--resolve`) may be blocked by the consent gate. Don't
  retry them; ask the user to test from their browser instead.

### Outcome on space-cook: the poisoning was on the SERVER only
Evenna opened `/api/health` from China with the VPN off and got `{"ok":true,…}`. Her network reached
workers.dev fine; only this server's DNS was poisoned. So:
- **Her browser test is what decides it**, not the server's curl. If her test passes, switch the
  frontend and don't buy a domain.
- **Tell her what success looks like BEFORE she opens the link.** She said "打不开呀…只有一段代码，什么都看不到"
  because she expected a web page. Say up front: "你会只看到一行 `{"ok":true…}`，这就是成功。这是后台检测地址，不是网页；
  网站还是 evenna.github.io/<repo>/".
- `"key": false` in the health JSON means the secret isn't set yet. Explain that in plain words.

### Setting the key + model (DeepSeek official)
- Before choosing `LLM_MODEL`, list the model names that are live right now:
  `curl -s https://api.deepseek.com/models -H "Authorization: Bearer $K"`. The newest fast model was
  `deepseek-flash`, not the `deepseek-chat` from older docs. Save the key to `/root/.deepseek_key`
  (chmod 600) and read it with `read -r K < file || true`.
- Set the secret without putting the key on the command line:
  `printf '%s' "$K" | npx --yes wrangler secret put LLM_API_KEY`, then run `wrangler deploy` again.
- **The server can't reach workers.dev, so test the deployed code locally.** Write the real key into
  `.dev.vars` (quoted), run `wrangler dev`, and cook one real pot through `127.0.0.1:8787`. It took
  4 cards, 1m52s and produced 4 ideas. That proves the key, the model and the code. Then push
  `api-config.js` and ask her to cook one pot on the live site, because you can't do that step
  yourself. Say that honestly in the report.
- If she pasted the key or token in the public thread instead of a DM, still finish the job. Then
  advise her to rotate the DeepSeek key (DM the new one, and swap it in about a minute with
  `secret put`) and to delete the CF token once no more backend changes are needed.

## Testing a deployed Worker route when the server can't reach workers.dev or the LLM (cron + KV)
`wrangler dev` won't help when this server can't reach the LLM API either. Running `wrangler tail` fails
with EPROTO SSL. The fix is to run the real call **inside Cloudflare** and read back the result. This
took about 4 minutes and proved a new `/api/research mode:'report'` route: 43s, 2600 Chinese characters.
1. Back up `wrangler.toml` and `src/index.js` to /tmp. Then run `wrangler kv namespace create RTEST`
   and note the returned id.
2. Make three temporary changes:
   - Add `[[kv_namespaces]] binding="RTEST" id="…"` and `[triggers] crons=["* * * * *"]` to the toml.
   - In the default export, add `async scheduled(ev,env,ctx){ … call the same internal function the
     route uses (e.g. chat(env, REPORT_SYS, user, …)) … ; await env.RTEST.put('r', JSON.stringify({ms, len, head})) }`.
   - Wrap that body in try/catch and write the error to KV too.
3. Deploy, wait about 150s, then read it back with
   `npx wrangler kv key get r --namespace-id <id> --remote`.
4. **Restore both files from /tmp, deploy again, and delete the namespace.** Then grep
   `scheduled|RTEST` in both files and expect 0 matches before you commit. Otherwise the cron keeps
   spending her LLM quota every minute.

## Long single-shot generation (a 1–2k-character report) behind the heartbeat stream
- Add a `mode` field to an existing endpoint, e.g. `/api/research {mode:'report', user}`, instead of
  creating a new route. That way CORS and the origin whitelist are reused.
- Cap the input at about 8000 characters and return 400 on empty input.
- Give the model call its own long timeout (about 100s).
- If the output comes back under about 200 characters, retry once with the non-thinking or faster
  call before returning an error.
- The frontend saves the report to localStorage (on a static Pages site the user's own browser is the
  database), and the UI treats "has a report" as the liked or studied flag.

## Rate limiting for classroom/public use (generous; block scripts, not students)
User requirement: "别搞得大家都用不了，学生想多玩几次没问题". Design used on space-cook (v43):
- **Key by an anonymous per-browser ID, not by IP.** A whole classroom shares one NAT IP, so a per-IP
  cap would lock out the class. In `api-config.js`, create `localStorage` id (`crypto.randomUUID()`) and
  wrap `window.fetch` to add header `X-SC-Client` on POSTs to the API origin. Keep IP only as a very
  loose backstop (≈class size × per-person limit).
- Worker: in-memory sliding window (`Map` key→timestamps, 10 min, prune when Map >20k). Per-isolate
  memory isn't global, but it's enough to stop runaway loops; no KV/D1 needed. Limits sized from real
  usage (one cook ≈40s → ~15/10min max for a human): cook 30, report 15, chat 60 per browser.
- Return `429 {error:'rate', retry}` + `Retry-After`. **CORS must allow the new header**
  (`Access-Control-Allow-Headers: Content-Type, X-SC-Client`) and **expose** `Retry-After`, or the
  browser fails preflight / can't read the wait. Deploy the Worker **before** the frontend that sends
  the header.
- Frontend: friendly toast ("厨房歇口气，约 N 分钟后再点"), and fall back to local generation where one
  exists — never an error screen.
- Test without network by importing the worker module in node and calling `w.fetch(new Request(...),
  env, {waitUntil(){}})` with forged `CF-Connecting-IP` / `X-SC-Client` headers; check that a second
  client ID on the same IP is unaffected.

## Pitfalls
- **Another session or the user may be pushing to the same repo while you work.** Twice in one
  session, two remote commits (v29–v32 art and animation) landed between `fetch` and `push`. Handle it
  like this:
  - Run `git fetch` again right before the push.
  - `git log HEAD..FETCH_HEAD` and `git diff <base> FETCH_HEAD --stat` show what they touched.
  - **Combine both sides:**
    - CSS conflicts: keep HEAD's block **and** yours (concatenate them).
    - Conflicts in a function you rewrote: take yours, and check that their change, such as new
      art/image calls, is still present in the merged result.
    - `?v=` strings: use a new version string newer than both.
  - Run `node --check` and the puppeteer test again, then push.
  - Tell the user plainly that their newer work was kept.
  - Resolve with `patch` or `terminal`; long `execute_code` rewrites mid-rebase can get blocked by
    the consent gate.
- Keep the old server running until the Worker is verified live; don't break the working site mid-migration.
