#!/usr/bin/env python3
"""Send SEO/GEO audit alerts to Slack, Discord, or generic JSON webhooks.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main() -> int:
    parser = argparse.ArgumentParser(description="Send audit alert to Slack/Discord webhook.")
    parser.add_argument("--webhook-url", default=os.environ.get("AXOMAI_WEBHOOK_URL", ""), help="Webhook URL")
    parser.add_argument("--title", required=True, help="Alert title")
    parser.add_argument("--message", required=True, help="Alert body text")
    parser.add_argument("--dry-run", action="store_true", help="Print payload without sending")
    args = parser.parse_args()

    payload = {
        "text": f"*{args.title}*\n{args.message}",
        "content": f"**{args.title}**\n{args.message}",
    }

    if args.dry_run or not args.webhook_url:
        print(json.dumps({
            "mode": "dry_run",
            "reason": "dry_run flag" if args.dry_run else "no webhook URL provided",
            "payload": payload,
        }, indent=2))
        return 0

    req = Request(
        args.webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(req, timeout=15) as resp:
            print(json.dumps({"status": resp.status, "delivered": True}, indent=2))
            return 0
    except (HTTPError, URLError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
