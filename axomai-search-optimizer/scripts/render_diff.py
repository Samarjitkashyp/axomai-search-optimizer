#!/usr/bin/env python3
"""Compare Raw HTTP HTML vs. JS-Rendered DOM to measure AI-crawler invisibility.

Uses Python stdlib + optional local Chrome/Edge headless or Playwright if installed.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from urllib.parse import urlparse

from fetch_and_parse import PageAuditParser, load_target


def extract_metrics(html: str, host: str) -> dict[str, object]:
    audit = PageAuditParser(base_host=host)
    audit.feed(html)
    words = re.findall(r"\b\w+\b", " ".join(audit.text_chunks))
    h1s = [h["text"] for h in audit.headings if h["tag"] == "H1"]
    return {
        "word_count": len(words),
        "h1_count": len(h1s),
        "headings_total": len(audit.headings),
        "jsonld_count": len(audit.jsonld_raw),
    }


def fetch_rendered_dom(url: str, timeout: int) -> tuple[str | None, str]:
    """Try Playwright first, then local Chrome/Edge --headless --dump-dom."""
    try:
        from playwright.sync_api import sync_playwright  # type: ignore

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, wait_until="networkidle", timeout=timeout * 1000)
            html = page.content()
            browser.close()
            return html, "playwright"
    except Exception:
        pass

    for bin_name in ["google-chrome", "chromium", "chrome", "msedge"]:
        exe = shutil.which(bin_name)
        if not exe:
            continue
        try:
            proc = subprocess.run(
                [exe, "--headless", "--disable-gpu", "--dump-dom", url],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
            if proc.returncode == 0 and len(proc.stdout) > 100:
                return proc.stdout, bin_name
        except Exception:
            continue

    return None, "none"


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare Raw HTML vs. JS-Rendered DOM.")
    parser.add_argument("url", help="Target public URL")
    parser.add_argument("--timeout", type=int, default=20, help="Timeout in seconds")
    args = parser.parse_args()

    url = args.url if args.url.startswith(("http://", "https://")) else "https://" + args.url
    try:
        _, final_url, raw_html = load_target(url, args.timeout)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1

    host = urlparse(final_url).netloc
    raw_metrics = extract_metrics(raw_html, host)
    rendered_html, engine = fetch_rendered_dom(final_url, args.timeout)

    if rendered_html is None:
        print(json.dumps({
            "url": final_url,
            "rendered_dom_available": False,
            "raw_html": raw_metrics,
            "note": "No headless browser (Playwright/Chrome/Edge) found; only raw HTML metrics reported.",
        }, indent=2))
        return 0

    rendered_metrics = extract_metrics(rendered_html, host)
    raw_wc = int(raw_metrics["word_count"])
    ren_wc = int(rendered_metrics["word_count"])
    hidden_pct = round(max(0.0, (ren_wc - raw_wc) / max(ren_wc, 1)) * 100, 1)

    print(json.dumps({
        "url": final_url,
        "rendered_dom_available": True,
        "renderer": engine,
        "raw_html": raw_metrics,
        "rendered_dom": rendered_metrics,
        "ai_crawler_invisibility_pct": hidden_pct,
        "status": "critical_csr_gap" if hidden_pct >= 50 else "ok",
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
