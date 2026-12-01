#!/usr/bin/env python3
"""Check Core Web Vitals (LCP, INP, CLS) and Lighthouse scores via PageSpeed API.

Uses only the Python standard library. Optional PSI_API_KEY env var supported.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


PSI_ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def run_psi(url: str, strategy: str, api_key: str | None, timeout: int) -> dict[str, object]:
    """Query Google PageSpeed Insights v5 API."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    params: list[tuple[str, str]] = [
        ("url", url),
        ("strategy", strategy),
        ("category", "performance"),
        ("category", "seo"),
        ("category", "accessibility"),
    ]
    if api_key:
        params.append(("key", api_key))

    full_url = f"{PSI_ENDPOINT}?{urlencode(params)}"
    req = Request(full_url, headers={"User-Agent": "AxomAISearchOptimizer/2.0"})

    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))

    lr = data.get("lighthouseResult", {})
    cats = lr.get("categories", {})
    audits = lr.get("audits", {})

    def score_pct(key: str) -> int | None:
        val = cats.get(key, {}).get("score")
        return round(val * 100) if isinstance(val, (int, float)) else None

    def metric_val(audit_id: str) -> str | None:
        return audits.get(audit_id, {}).get("displayValue")

    return {
        "url": url,
        "strategy": strategy,
        "scores": {
            "performance": score_pct("performance"),
            "seo": score_pct("seo"),
            "accessibility": score_pct("accessibility"),
        },
        "core_web_vitals_lab": {
            "LCP": metric_val("largest-contentful-paint"),
            "CLS": metric_val("cumulative-layout-shift"),
            "TBT_proxy_for_INP": metric_val("total-blocking-time"),
            "FCP": metric_val("first-contentful-paint"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch Core Web Vitals via PageSpeed Insights API.")
    parser.add_argument("url", help="Target public URL")
    parser.add_argument("--strategy", choices=["mobile", "desktop"], default="mobile")
    parser.add_argument("--timeout", type=int, default=45, help="HTTP timeout in seconds")
    args = parser.parse_args()

    api_key = os.environ.get("PSI_API_KEY")
    try:
        report = run_psi(args.url, args.strategy, api_key, args.timeout)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    except HTTPError as exc:
        print(json.dumps({"error": f"HTTP {exc.code}: {exc.reason}", "hint": "Set PSI_API_KEY env var if rate-limited."}, indent=2))
        return 1
    except (URLError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
