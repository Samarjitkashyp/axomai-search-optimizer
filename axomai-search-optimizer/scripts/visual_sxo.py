#!/usr/bin/env python3
"""Audit Desktop (1440x900) and Mobile (390x844) above-the-fold SXO & screenshots.

Uses Python stdlib + optional Playwright for live viewport/screenshot checks.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

from fetch_and_parse import load_target


def static_sxo_check(html: str) -> dict[str, object]:
    has_viewport = bool(re.search(r'<meta[^>]+name=["\']viewport["\']', html, re.IGNORECASE))
    cta_matches = re.findall(
        r'<(?:a|button)[^>]*>([^<]{2,40})</(?:a|button)>', html, re.IGNORECASE
    )
    action_ctas = [
        c.strip() for c in cta_matches
        if re.search(r"\b(start|get|try|book|download|sign\s*up|buy|audit|free)\b", c, re.IGNORECASE)
    ]
    return {
        "has_mobile_viewport_meta": has_viewport,
        "action_ctas_found": action_ctas[:8],
    }


def run_playwright_visual(url: str, out_dir: Path, timeout: int) -> dict[str, object] | None:
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except Exception:
        return None

    out_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, object] = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for name, vp in [("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 390, "height": 844})]:
            page = browser.new_page(viewport=vp)
            page.goto(url, wait_until="networkidle", timeout=timeout * 1000)
            shot_path = out_dir / f"sxo-{name}.png"
            page.screenshot(path=str(shot_path), full_page=False)

            metrics = page.evaluate("""() => {
                const hOverflow = document.documentElement.scrollWidth > window.innerWidth;
                const h1 = document.querySelector('h1');
                const h1Rect = h1 ? h1.getBoundingClientRect() : null;
                const btns = Array.from(document.querySelectorAll('a, button'));
                const ctaAboveFold = btns.some(el => {
                    const r = el.getBoundingClientRect();
                    return r.width > 40 && r.height > 20 && r.top >= 0 && r.bottom <= window.innerHeight;
                });
                return {
                    horizontal_overflow: hOverflow,
                    h1_above_fold: h1Rect ? (h1Rect.top >= 0 && h1Rect.top < window.innerHeight) : false,
                    cta_above_fold: ctaAboveFold
                };
            }""")
            metrics["screenshot"] = str(shot_path)
            results[name] = metrics
            page.close()
        browser.close()
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Desktop & Mobile above-the-fold SXO audit.")
    parser.add_argument("target", help="URL or local HTML file")
    parser.add_argument("--out-dir", default=".", help="Directory for screenshots (if Playwright installed)")
    parser.add_argument("--timeout", type=int, default=20, help="Timeout in seconds")
    args = parser.parse_args()

    try:
        _, final_url, html = load_target(args.target, args.timeout)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1

    static_info = static_sxo_check(html)
    pw_info = (
        run_playwright_visual(final_url, Path(args.out_dir), args.timeout)
        if final_url.startswith(("http://", "https://"))
        else None
    )

    print(json.dumps({
        "target": final_url,
        "static_sxo": static_info,
        "visual_browser_audit": pw_info if pw_info is not None else "skipped (install playwright for live desktop/mobile screenshots)",
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
