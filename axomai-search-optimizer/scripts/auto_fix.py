#!/usr/bin/env python3
"""Safe HTML metadata & JSON-LD auto-patcher (supports --dry-run and --apply).

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


def patch_html(
    html: str,
    description: str | None,
    canonical: str | None,
    add_viewport: bool,
    jsonld: dict[str, object] | None,
) -> tuple[str, list[str]]:
    """Return (patched_html, list_of_applied_changes)."""
    changes: list[str] = []
    insertions: list[str] = []

    if add_viewport and not re.search(r'<meta[^>]+name=["\']viewport["\']', html, re.IGNORECASE):
        insertions.append('  <meta name="viewport" content="width=device-width, initial-scale=1" />')
        changes.append("Added mobile viewport meta tag")

    if description and not re.search(r'<meta[^>]+name=["\']description["\']', html, re.IGNORECASE):
        safe_desc = description.replace('"', "&quot;")
        insertions.append(f'  <meta name="description" content="{safe_desc}" />')
        changes.append("Added meta description")

    if canonical and not re.search(r'<link[^>]+rel=["\']canonical["\']', html, re.IGNORECASE):
        safe_can = canonical.replace('"', "&quot;")
        insertions.append(f'  <link rel="canonical" href="{safe_can}" />')
        changes.append("Added canonical link tag")

    if jsonld and 'application/ld+json' not in html.lower():
        schema_str = json.dumps(jsonld, indent=2, ensure_ascii=False)
        insertions.append(f'  <script type="application/ld+json">\n{schema_str}\n  </script>')
        changes.append("Injected JSON-LD schema")

    if not insertions:
        return html, changes

    head_close = re.search(r"</head>", html, re.IGNORECASE)
    block = "\n".join(insertions) + "\n"
    if head_close:
        idx = head_close.start()
        return html[:idx] + block + html[idx:], changes
    return block + html, changes


def main() -> int:
    parser = argparse.ArgumentParser(description="Safely patch HTML files with missing SEO/AIO tags.")
    parser.add_argument("file", help="Path to target .html file")
    parser.add_argument("--description", help="Meta description to inject if missing")
    parser.add_argument("--canonical", help="Canonical URL to inject if missing")
    parser.add_argument("--viewport", action="store_true", help="Inject mobile viewport if missing")
    parser.add_argument("--jsonld-file", help="Optional JSON-LD file to inject if missing")
    parser.add_argument("--apply", action="store_true", help="Write changes to disk (default: dry-run)")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists() or not path.is_file():
        print(json.dumps({"error": f"File not found: {path}"}, indent=2))
        return 1

    jsonld_obj = None
    if args.jsonld_file:
        jsonld_obj = json.loads(Path(args.jsonld_file).read_text(encoding="utf-8"))

    original = path.read_text(encoding="utf-8", errors="replace")
    patched, changes = patch_html(
        original,
        description=args.description,
        canonical=args.canonical,
        add_viewport=args.viewport,
        jsonld=jsonld_obj,
    )

    if args.apply and changes:
        path.write_text(patched, encoding="utf-8")

    print(json.dumps({
        "file": str(path),
        "mode": "applied" if args.apply else "dry_run",
        "changes": changes,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
