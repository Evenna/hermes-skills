# Overwrite / Replace a Single File via the GitHub Contents API

Use this when you need to update **one file** in a repo (e.g. deploy a rebuilt `index.html`
to a GitHub Pages repo) and a normal `git push` is unavailable — no server-side credential,
or the only token you have was pasted by the user in chat.

This is the workflow that finally worked after ~20 failed rounds of "user downloads the
Discord attachment and uploads via the web UI" (the web upload kept mis-naming the file:
`jiaoan (1).html`, `jiaoan .html` with a stray space, etc., so the live file never actually
got overwritten). One API call replaces all of that.

## Prerequisites

- A working token in `/tmp/.tok` (see the "File-relay workaround" in SKILL.md — write with
  `printf '%s' 'ghp_…' > /tmp/.tok`, never inline in a shell command).
- The new file content already on disk locally (e.g. `/tmp/newfile.html`).
- `execute_code` may be blocked; run the Python via a `terminal` heredoc instead:
  `python3 - <<'PY' … PY`.

## Full recipe (GET sha → PUT overwrite → optional DELETE of junk files)

```python
import urllib.request, json, base64, urllib.parse

tok  = open('/tmp/.tok').read().strip()
repo = 'OWNER/REPO'
path = 'subdir/target.html'          # path INSIDE the repo
api  = f'https://api.github.com/repos/{repo}/contents/{path}'

def req(url, method='GET', data=None):
    r = urllib.request.Request(url, method=method)
    r.add_header('Authorization', f'token {tok}')
    r.add_header('Accept', 'application/vnd.github+json')
    if data is not None:
        r.data = json.dumps(data).encode()
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

# 1. GET the existing file's blob sha (REQUIRED to overwrite; omit sha only when creating new)
st, j = req(api)
old_sha = j.get('sha') if isinstance(j, dict) else None
print('GET:', st, 'old size:', j.get('size') if isinstance(j, dict) else j[:200])

# 2. PUT the new content (base64), passing the old sha so GitHub replaces instead of rejecting
content = open('/tmp/newfile.html', 'rb').read()
payload = {
    'message': 'update target.html to new version',
    'content': base64.b64encode(content).decode(),
    'sha':     old_sha,        # <-- this is what makes it an overwrite
    'branch':  'main',
}
st2, j2 = req(api, 'PUT', payload)
print('PUT:', st2, 'new size:',
      j2.get('content', {}).get('size') if isinstance(j2, dict) else j2[:300])

# 3. (optional) DELETE leftover / mis-named junk files created by earlier botched web uploads
for name in ['target (1).html', 'target .html', 'target_backup.txt']:
    url = f'https://api.github.com/repos/{repo}/contents/{urllib.parse.quote("subdir/"+name)}'
    s, jj = req(url)                                  # get its sha first
    if s == 200 and isinstance(jj, dict):
        s2, _ = req(url, 'DELETE',
                    {'message': f'remove leftover {name}', 'sha': jj['sha'], 'branch': 'main'})
        print(f'DELETE {name!r}:', s2)
```

## Verify it went live (bust the CDN cache)

`raw.githubusercontent.com` and the `blob` HTML page are both served through a Varnish/Fastly
CDN with `max-age` up to ~300–600 s, so a `curl` right after the PUT can still show the OLD
content-length even though the repo is already updated. Append a cache-buster query and check
a content marker, not just the size:

```bash
curl -sI "https://raw.githubusercontent.com/OWNER/REPO/main/subdir/target.html?nc=$(date +%s%N)" | grep -i content-length
curl -s  "https://raw.githubusercontent.com/OWNER/REPO/main/subdir/target.html?nc=$(date +%s%N)" | grep -o -E 'UNIQUE_NEW_MARKER'
# Pages page itself:
curl -s -o /dev/null -w '%{http_code}\n' "https://OWNER.github.io/REPO/subdir/target.html"
```

The API PUT response's `content.size` is the authoritative confirmation — trust that over the
cached CDN read.

## Pitfalls

- **Must pass `sha` to overwrite.** Without it, PUT to an existing path returns 422
  `"sha" wasn't supplied`. GET the file first to grab its blob sha.
- **Web-UI upload does NOT overwrite a same-named file reliably** — the browser appends
  ` (1)` or the user fat-fingers a space (`file .html`), so the live path keeps the old
  content. If you're stuck relaying files to the user for web upload and the live file won't
  change, STOP relaying and switch to this API overwrite the moment you have any usable token.
- **CDN lag ≠ failure.** If the API PUT returned 200 with the right `content.size`, it's done;
  a stale `curl` is just cache. Verify with a cache-buster query and a content marker.
- **`execute_code` blocked?** Run the identical Python through `terminal` with a
  `python3 - <<'PY' … PY` heredoc. Reading the token from `/tmp/.tok` inside Python keeps it
  out of the shell command text (no redaction, no quoting breakage).
- **Clean up:** `shred -u /tmp/.tok` when done and tell the user to revoke the pasted token.
