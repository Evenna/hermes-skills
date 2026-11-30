#!/usr/bin/env python3
"""Pages diagnostic for Evenna repos — run this BEFORE choosing where to put files.

Answers, without any api.github.com call inlined into a shell command (the security
layer scrubs token literals, so the token is read from the file at runtime here):

  1. Is Pages enabled, what build_type, and — critically — what is the SOURCE PATH?
     A repo sourced from `/docs` serves  evenna.github.io/<repo>/<subdir>/  ONLY for
     files under  docs/<subdir>/  ; a subtree at the repo root 404s forever.
  2. Did the most recent build actually succeed, and on which commit?

Usage:
    python3 scripts/pages_diag.py Evenna/zhinang-tuan
    python3 scripts/pages_diag.py Evenna/zhinang-tuan hci-agenda/index.html
"""
import json
import os
import sys
import urllib.request

TOKEN_FILE = os.path.join("/root", ".fdl_token")
DEFAULT_REPO = "Evenna/zhinang-tuan"


def get(url, token):
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "hermes",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as f:
            return f.status, json.load(f)
    except Exception as e:  # noqa: BLE001 - report, don't crash
        return getattr(e, "code", "ERR"), str(e)


def main():
    repo = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_REPO
    want = sys.argv[2] if len(sys.argv) > 2 else None
    token = open(TOKEN_FILE).read().strip()
    base = f"https://api.github.com/repos/{repo}"

    status, pages = get(f"{base}/pages", token)
    if not isinstance(pages, dict):
        print(f"pages: HTTP {status} -> {pages}")
        print("Pages not enabled here; either enable it (POST /pages) or pick another repo.")
        return
    src = pages.get("source") or {}
    print(f"pages: {pages.get('status')}  build_type={pages.get('build_type')}  url={pages.get('html_url')}")
    print(f"pages: source={src.get('branch')} branch, path={src.get('path')!r}")

    _, builds = get(f"{base}/pages/builds?per_page=3", token)
    if isinstance(builds, list):
        for b in builds:
            err = (b.get("error") or {}).get("message") or ""
            print(f"build: {b.get('status'):8} {b.get('created_at')}  {(b.get('commit') or '')[:8]}  {err}")

    if want:
        prefix = (src.get("path") or "/").strip("/")
        expected = f"{prefix}/{want}" if prefix else want
        print()
        print(f"file '{want}' on a path='{src.get('path')}' site must live at repo path: {expected}")
        print(f"if your files are at '{want}' instead, Pages will 404 them forever -> git mv them under {prefix}/")


if __name__ == "__main__":
    main()
