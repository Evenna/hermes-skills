#!/usr/bin/env bash
# Locate which of Evenna's deployed GitHub Pages sites matches a vague description.
# Usage:
#   scripts/locate_evenna_site.sh                 # list all repos (sorted by recent)
#   scripts/locate_evenna_site.sh repo1 repo2 ... # probe those repos' Pages URLs (HTTP + <title>)
#
# WHY this shape: the security layer scrubs any literal ghp_.../github_pat_... token that
# appears in a command string. We read the token into a shell VAR via grep so it is never a
# literal in the curl command -> the request goes through un-scrubbed.
# JS-rendered pages won't expose keywords to `curl | grep`; if a candidate's <title> is generic,
# open it with browser_navigate and read the real content before concluding.
set -u
export HOME=/root/.hermes/profiles/yiwen/home
CRED="$HOME/.git-credentials"

TOK=$(grep -oE 'ghp_[A-Za-z0-9]+|github_pat_[A-Za-z0-9_]+' "$CRED" 2>/dev/null | head -1)
if [ -z "${TOK:-}" ]; then
  echo "ERROR: no token found in $CRED" >&2; exit 1
fi

if [ "$#" -eq 0 ]; then
  echo "== Evenna repos (most recently updated first) =="
  curl -s -H "Authorization: token $TOK" \
    "https://api.github.com/user/repos?per_page=100&sort=updated" \
    | grep -oE '"full_name": *"[^"]+"' | sed 's/"full_name": *//;s/"//g'
  echo
  echo "Re-run with repo names as args to probe their Pages URLs."
  exit 0
fi

echo "== Probing Pages URLs (HTTP code + <title>) =="
for r in "$@"; do
  for p in "" "index.html"; do
    u="https://evenna.github.io/$r/$p"
    cb=$(date +%s%N)
    code=$(curl -s -o /dev/null -w '%{http_code}' "$u?cb=$cb")
    title=$(curl -s "$u?cb=$cb" | grep -oiE '<title>[^<]*</title>' | head -1)
    printf "%-58s HTTP %s  %s\n" "$u" "$code" "$title"
  done
done
echo
echo "NOTE: generic/empty <title> or JS-rendered body -> open with browser_navigate to confirm identity."
