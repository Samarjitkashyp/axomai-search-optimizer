#!/usr/bin/env python3
"""CI/CD SEO & AI-Readiness gate for built HTML directories or single files.

Exits with code 1 if critical SEO/AIO/JSON-LD regressions are detected.
Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse

from fetch_and_parse import PageAuditParser, parse_jsonld_blocks


def check_html_file(html_path: Path) -> list[str]:
    """Return a list of critical failure messages for a single HTML file."""
    html = html_path.read_text(encoding="utf-8", errors="replace")
    audit = PageAuditParser(base_host=urlparse("https://localhost").netloc)
    audit.feed(html)

    failures: list[str] = []
    title = re.sub(r"\s+", " ", audit.title).strip()
    robots = audit.meta.get("robots", "").lower()
    h1_count = sum(1 for h in audit.headings if h["tag"] == "H1")
    word_count = len(re.findall(r"\b\w+\b", " ".join(audit.text_chunks)))

    if "noindex" in robots:
        failures.append("robots meta contains 'noindex'")
    if not title:
        failures.append("missing <title>")
    elif len(title) > 65:
        failures.append(f"<title> too long ({len(title)} chars > 65)")
    if h1_count == 0:
        failures.append("missing <h1>")
    elif h1_count > 1:
        failures.append(f"multiple <h1> tags ({h1_count})")

    for idx, block in enumerate(parse_jsonld_blocks(audit.jsonld_raw)):
        if not block.get("valid"):
            failures.append(f"invalid JSON-LD block #{idx + 1}: {block.get('error')}")

    if word_count < 60 and audit.script_src_count >= 2 and audit.has_spa_root:
        failures.append("high CSR risk: SPA shell with < 60 visible words")

    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description="CI/CD SEO & AI-Readiness quality gate.")
    parser.add_argument("target", help="HTML file or build output directory (e.g. dist, out)")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(json.dumps({"error": f"Target not found: {target}"}, indent=2))
        return 1

    html_files = [target] if target.is_file() else sorted(target.rglob("*.html"))
    if not html_files:
        print(json.dumps({"error": f"No .html files found in {target}"}, indent=2))
        return 1

    failed_pages: dict[str, list[str]] = {}
    for html_file in html_files:
        issues = check_html_file(html_file)
        if issues:
            failed_pages[str(html_file)] = issues

    summary = {
        "files_checked": len(html_files),
        "files_failed": len(failed_pages),
        "passed": len(failed_pages) == 0,
        "failures": failed_pages,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
