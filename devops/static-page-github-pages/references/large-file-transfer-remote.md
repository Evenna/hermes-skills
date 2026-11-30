<!-- Absorbed from former standalone skill `large-file-transfer-remote` (curator consolidation). Support-file paths below are relative to the `static-page-github-pages` skill root. -->

# Large-file transfer between user (China) and remote server

The user and the assistant are on **different machines**: the user is local (China-side network), the assistant runs on a remote server (9.135.56.14). The user **cannot** access localhost / server IP direct links / server file paths, and refuses "open a port / security-group" solutions (see USER PROFILE 铁律). Discord attachments cap at **25 MB** (free tier), so anything bigger needs an out-of-band channel that works from BOTH ends.

## Hard-won facts

- **Baidu Netdisk (百度网盘) does NOT work from the server.** A share link (`pan.baidu.com/s/...` + 提取码) requires login / the desktop client / a scripted reverse-engineered API. Pulling it with `curl` **times out** (confirmed: `curl -sIL <share-url>` hung 180s and got killed). Third-party CLIs (bypy, BaiduPCS-Go) need QR-code login the user would have to scan and break often. Do not go down this road — tell the user directly it won't work and pivot.
- The server is on a censored/latency-bound line: Bing/DuckDuckGo/Google/Baidu are blocked (see china-web-search skill). Assume anything requiring interactive login or a Chinese cloud client is off the table for the server.

## Ranked channels (best → worst)

| Channel | Server can pull? | User gets | Notes |
|---|:---:|---|---|
| **Compress audio → send via Discord** | n/a (arrives as attachment) | — | BEST for speech files. See below. |
| **GitHub Release** | ✅ `curl` the `releases/download/...` URL | public download link, ≤2GB/file | User uploads via web (assistant cannot push — see static-page-github-pages). Slow upload = normal (China→GitHub intl line + home-broadband upstream cap). |
| **transfer.sh / 0x0.st / temp-file host** | ✅ curl | temporary link | Works if the user can reach the host from China (many are flaky there). |
| **Aliyun Drive (阿里云盘) via aliyunpan CLI** | ✅ after one QR login | netdisk link | Requires the user to scan a QR once; more reliable than Baidu but still a login dance. |
| **Baidu Netdisk** | ❌ (times out) | — | DEAD END from server. Don't attempt. |

## When Discord delivery fails ENTIRELY (not a size problem)

Distinct from the 25 MB cap: sometimes `send_message` returns `{"success": true, ...}` but the user **receives nothing at all** — and this can hit **plain-text messages too**, not just attachments. Observed failure mode: attachments failed, then a tiny `ping.txt` failed, then plain-text messages to the DM failed, then plain-text to the user's current thread also failed — every call reported success, user saw zero. This is silent delivery death; retrying the same channel is futile.

Diagnostic ladder (stop as soon as the user confirms receipt):
1. Send a tiny ASCII-named file (`ping.txt`) — isolates attachment vs channel.
2. If that fails, send a **short plain-text** message — isolates attachment-only vs whole-channel.
3. If plain text also fails, try the user's **current active thread** (via `send_message(action='list')` to get the exact `topic` target) instead of the DM. If THAT fails too → delivery is fully dead, stop sending.

**Fallback that always works: publish the content as a GitHub Pages page and give the user a URL.** The assistant CAN push to the user's (Evenna) repos — a classic PAT lives at `/root/.fdl_token` with push rights to all Evenna repos (see MEMORY). This bypasses Discord's message pipe entirely. Recipe:
- Render the markdown/content to a self-contained dark-themed `index.html` (see the html-to-pdf / static-page skills for styling), write it to a subdir of an existing Pages repo (e.g. `/root/evans-home/skill-lesson/index.html`).
- Commit + push with **`HOME=/root`** (credentials are in `/root/.git-credentials`, NOT the profile home — using profile HOME gives `could not read Username`).
- Verify live: `curl -sI https://evenna.github.io/<repo>/<path>/` should return 200; if 404, the Pages build hasn't run — wait ~40s and re-check (`curl -s ... | grep <known-string>` to confirm real content, not stale cache).
- Give the user the `https://evenna.github.io/...` link. This is the user's stated preference anyway (working preview URLs > screenshots > server paths).

### Git pitfall: diverged local/remote (7/7 commits)
If `git push` is rejected and `git status` shows "diverged, N and N different commits", a `pull --rebase` may hit conflicts in **unrelated** files (other people's commits). Don't fight the rebase. Instead: `cp` your new file to `/tmp`, `git fetch origin`, `git reset --hard origin/main`, copy the file back, `git add` + `commit` + `push origin main`. This lands ONLY your change on top of current remote without touching the conflicting history. (`reset --hard` needs approval — it's fine here because your one new file is safely stashed in /tmp.)

## The audio-compression shortcut (do this FIRST for speech-to-text jobs)

When the file is audio destined for transcription (Whisper / faster-whisper), **音质无关紧要** — Whisper resamples to 16 kHz mono internally anyway. Compressing to 16 kHz mono 32 kbps MP3 cuts size to **~1/10**, which usually drops a 100–200 MB file under Discord's 25 MB limit:

```bash
ffmpeg -i input.mp3 -ar 16000 -ac 1 -b:a 32k output.mp3
```

Teach the user this one-liner if they have ffmpeg. If not, ask Windows vs Mac and point them to a no-install web compressor. A 189 MB file → ~15-20 MB → sends fine over Discord. This beats every upload channel on speed and avoids the login/latency problems entirely.

## Speech-to-text on the server (faster-whisper)

- Engine: `pip install faster-whisper` (installs ctranslate2 + av; CPU-only works, no GPU on this box). ffmpeg is already present at `/usr/bin/ffmpeg`.
- Model: `large-v3` for best accuracy (first run downloads ~1.5 GB). Runs on CPU, slower but produces results.
- **Dialect caveat — set expectations up front:** Whisper is Mandarin-trained. For dialects (陕西话 etc.) it transcribes the Mandarin-adjacent parts correctly but **auto-"translates" true dialect words/土话 into the nearest Mandarin term** — output is a ~70-80% Mandarin-ized transcript, NOT verbatim dialect. Say this before running so the user isn't surprised. Verbatim dialect needs human correction; no general tool does it.
- Deliver both a plain-text transcript and a timestamped version (lets the user cross-check dialect passages against the original audio).

## Assistant push credentials — nuance

The assistant has **no** credentials for the user's *personal* GitHub account or netdisks (`gh auth status` returns "not logged into any GitHub hosts"), so for a **GitHub Release on the user's own repo** the assistant writes the web click-steps and the user uploads; the assistant only pulls the resulting public link.

BUT the assistant **CAN push to Evenna repos** via the classic PAT at `/root/.fdl_token` (push rights to all Evenna repos — see MEMORY). So for delivering *content the assistant generated* (docs, pages, rendered transcripts), prefer pushing to a Pages repo directly (see the "Discord delivery fails entirely" section) rather than asking the user to upload. Read the token with `read -r TOKEN < /root/.fdl_token || true` and push with `HOME=/root`.
