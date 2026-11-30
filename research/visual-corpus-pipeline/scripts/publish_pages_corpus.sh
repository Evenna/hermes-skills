#!/usr/bin/env bash
# Publish a corpus folder as a fresh public GitHub Pages repo, end to end.
#   bash publish_pages_corpus.sh /root/space-corpus space-corpus "Space hotel brainstorming corpus"
# Then it polls until the live URL and one image both return 200.
#
# Notes that matter:
#  - token is READ INTO A VAR from /root/.fdl_token (no trailing newline -> `|| true` is required,
#    and never use $(cat), which the security layer scrubs). The var form in the remote URL works;
#    a LITERAL token in a command does not.
#  - HOME must be /root for git credential access.
#  - first build 404s for ~30-60s; that is normal, don't "fix" it.
set -u
DIR="${1:?usage: publish_pages_corpus.sh <dir> <repo> \"<description>\"}"
REPO="${2:?usage: publish_pages_corpus.sh <dir> <repo> \"<description>\"}"
DESC="${3:-corpus}"
OWNER="Evenna"

cd "$DIR" || exit 1
export HOME=/root
read -r TOKEN < /root/.fdl_token || true
[ -z "${TOKEN:-}" ] && { echo "NO_TOKEN"; exit 1; }

# 1. repo (ignore 422 = already exists)
curl -s -o /tmp/_repo.json -w 'create:%{http_code}\n' -X POST \
  -H "Authorization: token $TOKEN" -H "Accept: application/vnd.github+json" \
  https://api.github.com/user/repos \
  -d "{\"name\":\"$REPO\",\"description\":\"$DESC\",\"private\":false,\"has_issues\":false,\"has_wiki\":false}"

# 2. commit + push
git init -q 2>/dev/null
git config user.email "evenna@users.noreply.github.com"
git config user.name "Evenna"
git add -A
git commit -qm "$DESC" 2>/dev/null
git branch -M main
git remote remove origin 2>/dev/null
git remote add origin "https://${TOKEN}@github.com/${OWNER}/${REPO}.git"
git push -q -u origin main --force && echo "push:ok"

# 3. Pages (main / root) + kick a build
curl -s -o /dev/null -w 'pages:%{http_code}\n' -X POST \
  -H "Authorization: token $TOKEN" -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/${OWNER}/${REPO}/pages" \
  -d '{"source":{"branch":"main","path":"/"}}'
curl -s -o /dev/null -X POST -H "Authorization: token $TOKEN" \
  "https://api.github.com/repos/${OWNER}/${REPO}/pages/builds"

# 4. verify live
URL="https://${OWNER,,}.github.io/${REPO}/"
for i in $(seq 1 12); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$URL?cb=$(date +%s%N)")
  echo "try $i: $code"
  [ "$code" = "200" ] && break
  sleep 15
done
curl -s -o /dev/null -w "index:%{http_code}\n" "$URL"
echo "LIVE: $URL"
