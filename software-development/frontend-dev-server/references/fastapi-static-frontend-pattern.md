# FastAPI + Static Frontend Repo Pattern

Reference: `Evenna/zhinang-tuan` (2026-06-20)

## Typical repo layout

```
project/
├── index.html                   # Static frontend — serve with python3 -m http.server
├── assets/                      # Images, icons, etc.
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point — includes api_router, init_db on startup
│   │   ├── api/routers/         # API route handlers
│   │   ├── core/config.py       # pydantic-settings BaseSettings, reads .env
│   │   ├── db/session.py        # SQLAlchemy engine + init_db()
│   │   ├── db/models.py         # ORM models
│   │   ├── services/            # Business logic (recommend, chat, importer)
│   │   └── tasks/               # Data import CLI tasks
│   ├── requirements.txt
│   └── .env.example             # Template — often has truncated/placeholder values
├── data/
│   └── people_dataset_v1.json   # Source data for import
└── scripts/                     # Utility scripts
```

## Startup sequence (remote server)

```bash
# 1. Frontend (background)
cd /root/project && python3 -m http.server 8126 --bind 0.0.0.0
# → http://9.135.56.14:8126/?mode=preview

# 2. Backend venv + deps
cd /root/project/backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -q

# 3. Create .env with correct absolute DB path
python3 -c "
content = '''APP_NAME=...
DATABASE_URL=sqlite:////root/project/backend/data/app.db
CORS_ORIGINS=[\"http://9.135.56.14:8126\",\"http://127.0.0.1:8126\"]
DEEPSEEK_API_KEY=
'''
open('.env', 'w').write(content)
"

# 4. Create DB dir
mkdir -p /root/project/backend/data

# 5. Backend (background)
source .venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000

# 6. Health check
curl -s http://localhost:8000/api/health

# 7. Import data (if applicable)
python3 -m app.tasks.import_people_data
# or whatever the README says
```

## Common .env fields

| Field | Notes |
|---|---|
| `DATABASE_URL` | Must be absolute 4-slash path for SQLite when running from subdir |
| `CORS_ORIGINS` | JSON array; include server IP for remote access |
| `DEEPSEEK_API_KEY` | Optional for basic startup; needed for AI features |
| `MAX_CONTEXT_CHUNKS` | Controls retrieval window size |
| `RECOMMENDATION_TOP_K` | Number of recommendations to return |

## Health check response shape

```json
{"status": "ok", "database": "ok", "deepseek_configured": false}
```

`deepseek_configured: false` is fine for preview mode — just means AI features won't work until an API key is set.

## Modes

- `?mode=preview` — all-local, no API calls, good for UI testing
- `?mode=api` — routes calls to `http://localhost:8000/api`

## Pitfall: hardcoded `127.0.0.1` in `API_BASE` breaks remote API mode

Frontend `index.html` typically has a constant like:

```js
const API_BASE = 'http://127.0.0.1:8000/api';
const DEFAULT_APP_MODE = 'preview';
```

This works on the developer's local machine but **fails when the server is remote** — the browser on the user's laptop tries to connect to `127.0.0.1:8000` which is their own machine, not the server.

**When the user asks for "接了api的真实链接" / the real API-connected link**, always:

1. `grep -n "API_BASE\|127.0.0.1\|localhost" index.html` to find the constant
2. Patch it to the server's public IP:
   ```js
   const API_BASE = 'http://9.135.56.14:8000/api';
   const DEFAULT_APP_MODE = 'api';
   ```
3. Make sure CORS_ORIGINS in `.env` includes the frontend origin (e.g. `http://9.135.56.14:8126`)
4. Provide the user with the API key prompt if `deepseek_configured: false`

Note: if the frontend is deployed to GitHub Pages but the backend is on the server, the `API_BASE` must use the server's full public IP — GitHub Pages can only serve the static frontend, never the backend.

## Pitfall: GitHub Pages (HTTPS) cannot call HTTP backend — Mixed Content blocked

When the user wants a **GitHub Pages public link that calls the real API**, there's a hard browser constraint: GitHub Pages is served over HTTPS, but the backend on the server is plain HTTP. The browser blocks all `http://` fetch calls from an `https://` page with:

```
Mixed Content: The page at 'https://evenna.github.io/...' was loaded over HTTPS, but
requested an insecure resource 'http://9.135.56.14:8000/api/...'. This request has been blocked.
```

**The user asking for "github预览链接" + "接了api的真实链接" together means they need HTTPS→HTTPS.** You cannot satisfy both with a bare server IP.

### Solution A — ngrok HTTPS tunnel (fastest, no domain needed)

ngrok wraps the backend port with a free HTTPS URL:

```bash
# Install
curl -sL https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz | tar -xz -C /usr/local/bin/

# Configure auth token (user gets it from https://dashboard.ngrok.com/get-started/your-authtoken)
ngrok config add-authtoken <TOKEN>

# Start tunnel (background)
ngrok http 8000 --log=stdout
# Output: Forwarding https://abc123.ngrok-free.app -> http://localhost:8000
```

Then patch `API_BASE` in `index.html` to the ngrok HTTPS URL and push to GitHub Pages:
```js
const API_BASE = 'https://abc123.ngrok-free.app/api';
```

**Caveat**: free ngrok URLs change on every restart. Each time the server restarts, the URL changes and you must update `index.html` + push again.

### Solution B — Server HTTPS via Caddy (permanent, requires domain)

If the user has a domain, use Caddy as a reverse proxy with auto-TLS:

```bash
# Install Caddy (on the server)
# Caddyfile:
api.yourdomain.com {
    reverse_proxy localhost:8000
}
```

Then `API_BASE = 'https://api.yourdomain.com/api'` — permanent, no restarts needed.

### Solution C — Accept HTTP-only link (no GitHub Pages)

If the user is okay with a non-GitHub-Pages URL, just give them:
`http://9.135.56.14:8126/?mode=api`

This works fine since both the frontend and backend are HTTP. Only fails if they specifically want `https://evenna.github.io/...`.

### Decision tree

```
User wants GitHub Pages link AND real API?
  → HTTPS/HTTP mismatch problem
  → Ask: do you have a domain? → Yes → Caddy/nginx reverse proxy
                                → No  → ngrok (ask for authtoken)
  
User is okay with server IP link?
  → http://9.135.56.14:<port>/?mode=api — works immediately, no cert needed
```
