#!/usr/bin/env python3
"""Detect content decay (stale years, missing dates) and outbound link rot.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fetch_and_parse import load_target


def check_url_status(url: str, timeout: int) -> int:
    req = Request(url, method="HEAD", headers={"User-Agent": "AxomAISearchOptimizer/5.0"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            return resp.status
    except HTTPError as exc:
        return exc.code
    except (URLError, OSError):
        return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Check content freshness and outbound link rot.")
    parser.add_argument("target", help="URL, .html, or .md file")
    parser.add_argument("--current-year", type=int, default=datetime.now().year)
    parser.add_argument("--check-links", action="store_true", help="Verify outbound HTTP(S) links (up to 15)")
    parser.add_argument("--timeout", type=int, default=10)
    args = parser.parse_args()

    try:
        _, final_url, text = load_target(args.target, args.timeout)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1

    years = [int(y) for y in re.findall(r"\b(20[1-2][0-9])\b", text)]
    stale_years = sorted({y for y in years if y <= args.current_year - 2})

    has_modified_date = bool(
        re.search(r"(dateModified|updated|last\s+updated)", text, re.IGNORECASE)
    )

    outbound_urls = sorted(set(re.findall(r"https?://[^\s\)\"'>]+", text)))[:15]
    broken_outbound: list[dict[str, object]] = []
    if args.check_links:
        for u in outbound_urls:
            st = check_url_status(u, args.timeout)
            if st == 0 or st >= 400:
                broken_outbound.append({"url": u, "status": st})

    print(json.dumps({
        "target": final_url,
        "current_year": args.current_year,
        "stale_years_detected": stale_years,
        "has_updated_or_modified_signal": has_modified_date,
        "outbound_urls_found": len(outbound_urls),
        "broken_outbound_links": broken_outbound if args.check_links else "skipped (pass --check-links to verify)",
        "freshness_status": "needs_refresh" if (stale_years or not has_modified_date or broken_outbound) else "fresh",
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
