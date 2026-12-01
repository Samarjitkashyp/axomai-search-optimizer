#!/usr/bin/env python3
"""Submit updated URLs to IndexNow (Bing, DuckDuckGo, ChatGPT/Copilot ecosystems).

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"


def main() -> int:
    parser = argparse.ArgumentParser(description="Ping IndexNow API for instant URL indexing.")
    parser.add_argument("--host", required=True, help="Site hostname, e.g. example.com")
    parser.add_argument("--key", required=True, help="IndexNow verification key")
    parser.add_argument("--urls", nargs="+", required=True, help="One or more updated URLs")
    parser.add_argument("--key-location", help="Optional custom URL to <key>.txt")
    parser.add_argument("--dry-run", action="store_true", help="Print payload without sending HTTP request")
    args = parser.parse_args()

    payload: dict[str, object] = {
        "host": args.host,
        "key": args.key,
        "urlList": args.urls,
    }
    if args.key_location:
        payload["keyLocation"] = args.key_location

    if args.dry_run:
        print(json.dumps({"mode": "dry_run", "endpoint": INDEXNOW_ENDPOINT, "payload": payload}, indent=2))
        return 0

    req = Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    try:
        with urlopen(req, timeout=15) as resp:
            print(json.dumps({"status": resp.status, "submitted_urls": len(args.urls)}, indent=2))
            return 0
    except HTTPError as exc:
        print(json.dumps({"error": f"HTTP {exc.code}: {exc.reason}"}, indent=2))
        return 1
    except (URLError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
