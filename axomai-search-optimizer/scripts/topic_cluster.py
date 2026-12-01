#!/usr/bin/env python3
"""Cluster local docs/content or crawl_site.py JSON into Topic Authority hubs.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys


STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "how", "what",
    "why", "guide", "best", "into", "using", "about", "are", "was", "were",
}


def tokenize(text: str) -> list[str]:
    return [
        w for w in re.findall(r"[a-z0-9]+", text.lower())
        if len(w) >= 3 and w not in STOPWORDS
    ]


def load_items_from_dir(source_dir: Path) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for p in sorted(source_dir.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".md", ".mdx", ".html", ".htm"}:
            continue
        raw = p.read_text(encoding="utf-8", errors="replace")
        title_match = re.search(r"^#\s+(.+)$|<title>(.*?)</title>", raw, re.MULTILINE | re.IGNORECASE)
        title = (title_match.group(1) or title_match.group(2) or p.stem) if title_match else p.stem
        items.append({"url": p.relative_to(source_dir).as_posix(), "title": title.strip()})
    return items


def cluster_pages(items: list[dict[str, str]]) -> dict[str, object]:
    clusters: dict[str, list[dict[str, str]]] = defaultdict(list)
    for item in items:
        tokens = tokenize(f"{item['title']} {item['url']}")
        hub = tokens[0] if tokens else "general"
        clusters[hub].append(item)

    report_clusters = []
    for hub, pages in sorted(clusters.items(), key=lambda kv: -len(kv[1])):
        has_pillar = any(
            len(p["url"].strip("/").split("/")) <= 1 or "index" in p["url"].lower() or "guide" in p["title"].lower()
            for p in pages
        )
        report_clusters.append({
            "topic_hub": hub,
            "page_count": len(pages),
            "has_probable_pillar_page": has_pillar,
            "recommendation": "Add a central pillar/hub page linking these sub-pages" if len(pages) >= 2 and not has_pillar else "ok",
            "pages": pages,
        })

    return {
        "total_pages": len(items),
        "total_clusters": len(report_clusters),
        "clusters": report_clusters,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build topic clusters and detect missing pillar pages.")
    parser.add_argument("target", help="Directory of .md/.html files OR crawl_site.py JSON file")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(json.dumps({"error": f"Target not found: {target}"}, indent=2))
        return 1

    if target.is_dir():
        items = load_items_from_dir(target)
    else:
        data = json.loads(target.read_text(encoding="utf-8", errors="replace"))
        pages = data.get("pages", {})
        items = [{"url": u, "title": str(info.get("title") or u)} for u, info in pages.items()]

    print(json.dumps(cluster_pages(items), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
