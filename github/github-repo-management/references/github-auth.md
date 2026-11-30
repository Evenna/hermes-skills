# GitHub Authentication Reference

## Detection Flow

```bash
git --version
gh --version 2>/dev/null || echo "gh not installed"
gh auth status 2>/dev/null || echo "gh not authenticated"
git config --global credential.helper 2>/dev/null || echo "no git credential helper"
```

Decision tree: if `gh auth status` authenticated → use gh; if gh installed but not authed → use `gh auth` method; if no gh → use git-only method.

---

## Method 1: Git-Only Authentication (No gh, No sudo)

### Option A: HTTPS with PAT (Recommended)

1. Create PAT at `https://github.com/settings/tokens` (classic, scopes: `repo`, `workflow`, `read:org`, 90-day expiry)
2. `git config --global credential.helper store`
3. `git ls-remote https://github.com/<username>/<repo>.git` (triggers credential prompt — enter PAT as password)
4. Optionally embed token directly: `git remote set-url origin https://<user>:<token>@github.com/<owner>/<repo>.git`
5. `git config --global user.name "..."` / `git config --global user.email "..."`

### Option B: SSH Key Authentication

1. `ls -la ~/.ssh/id_*.pub` (check existing)
2. `ssh-keygen -t ed25519 -C "email" -f ~/.ssh/id_ed25519 -N ""`
3. Add `~/.ssh/id_ed25519.pub` at `https://github.com/settings/keys`
4. `ssh -T git@github.com` → expect `Hi <username>! You've successfully authenticated...`
5. `git config --global url."git@github.com:".insteadOf "https://github.com/"`

---

## Method 2: gh CLI Authentication

- **Interactive browser**: `gh auth login` → GitHub.com → HTTPS → browser
- **Headless / token-based**: `echo "<TOKEN>" | gh auth login --with-token` then `gh auth setup-git`
- **Verify**: `gh auth status`

---

## Using GitHub API Without gh (curl)

```bash
export GITHUB_TOKEN="<token>"
curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user
```

Extract token from stored credentials:
```bash
grep "github.com" ~/.git-credentials 2>/dev/null | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|'
```

## Auth Detection Helper (inline)

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then echo "AUTH_METHOD=gh"
elif [ -n "$GITHUB_TOKEN" ]; then echo "AUTH_METHOD=curl"
elif [ -f ~/.hermes/.env ] && grep -q "^GITHUB_TOKEN=" ~/.hermes/.env; then
  export GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" ~/.hermes/.env | head -1 | cut -d= -f2 | tr -d '\n\r')
  echo "AUTH_METHOD=curl"
elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
  export GITHUB_TOKEN=$(grep "github.com" ~/.git-credentials | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
  echo "AUTH_METHOD=curl"
else echo "AUTH_METHOD=none"; fi
```

Or source the helper script: `source scripts/gh-env.sh`

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `git push` asks for password | Use PAT as password, or switch to SSH |
| `remote: Permission to X denied` | Token lacks `repo` scope — regenerate |
| `fatal: Authentication failed` | Stale cache — `git credential reject` then re-auth |
| SSH port 22 refused | Use port 443 via `~/.ssh/config`: `Hostname ssh.github.com`, `Port 443` |
| Credentials not persisting | Check `git config --global credential.helper` must be `store` or `cache` |
| Multiple accounts | Use SSH with different key aliases in `~/.ssh/config` |
| `gh: command not found` + no sudo | Use Method 1 |
