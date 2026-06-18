#!/usr/bin/env python3

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

import md_websocket


ENVIRONMENTS = {
    "prod": "https://external-api.kalshi.com/trade-api/v2/portfolio/balance",
    "demo": "https://external-api.demo.kalshi.co/trade-api/v2/portfolio/balance",
}


def build_headers(api_key_file, private_key_file):
    os.environ["KALSHI_API_KEY"] = md_websocket._load_text_file(api_key_file).strip()
    signed_headers = md_websocket._kalshi_headers(private_key_file)
    return {
        "Accept": "application/json",
        **signed_headers,
    }


def check_environment(name, url, headers):
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
            print(f"[{name}] HTTP {resp.status}")
            print(body)
            return 0
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"[{name}] HTTP {exc.code}")
        print(body)
        return 1
    except Exception as exc:
        print(f"[{name}] ERROR")
        print(str(exc))
        return 2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-key-file", default=os.path.expanduser("~/.ssh/md_kalshi.pub"))
    parser.add_argument("--private-key-file", default=os.path.expanduser("~/.ssh/md_kalshi"))
    parser.add_argument(
        "--environment",
        choices=["prod", "demo", "both"],
        default="both",
    )
    args = parser.parse_args()

    for path in [args.api_key_file, args.private_key_file]:
        if not os.path.isfile(path):
            print(f"Missing file: {path}", file=sys.stderr)
            return 2

    headers = build_headers(args.api_key_file, args.private_key_file)
    environments = ENVIRONMENTS.items() if args.environment == "both" else [(args.environment, ENVIRONMENTS[args.environment])]

    worst_rc = 0
    for name, url in environments:
        worst_rc = max(worst_rc, check_environment(name, url, headers))
    return worst_rc


if __name__ == "__main__":
    raise SystemExit(main())
