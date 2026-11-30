#!/usr/bin/env python3
"""Validate Feishu App ID / App Secret against the Feishu cloud WITHOUT
touching the running gateway. Proves creds are correct before you restart.

Usage:
    python validate_feishu_creds.py <app_id> <app_secret>

Run it with the gateway's venv python so lark_oapi (if needed) resolves,
though this probe uses only stdlib:
    /root/<profile>/.venv/bin/python validate_feishu_creds.py cli_xxx secret_xxx

code==0 + a tenant_access_token prefix means the credentials are valid.
For lark international domain, swap open.feishu.cn -> open.larksuite.com.
"""
import json
import sys
import urllib.request


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: validate_feishu_creds.py <app_id> <app_secret>")
        return 2
    app_id, app_secret = sys.argv[1], sys.argv[2]
    data = json.dumps({"app_id": app_id, "app_secret": app_secret}).encode()
    url = ("https://open.feishu.cn/open-apis/auth/v3/"
           "tenant_access_token/internal")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"})
    try:
        resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
    except Exception as e:  # noqa: BLE001
        print(f"request failed: {e}")
        return 1
    print("code:", resp.get("code"), "| msg:", resp.get("msg"))
    if resp.get("code") == 0:
        tok = str(resp.get("tenant_access_token"))[:12]
        print(f"OK creds valid. token prefix: {tok}... expire:",
              resp.get("expire"), "s")
        return 0
    print("BAD creds:", resp)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
