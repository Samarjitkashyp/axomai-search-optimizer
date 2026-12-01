#!/usr/bin/env python3
"""Audit hreflang/x-default tags and pSEO duplicate boilerplate across pages.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

from fetch_and_parse import PageAuditParser, load_target


class _HreflangParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hreflangs: list[dict[str, str]] = []
        self.canonical: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "link":
            return
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        rel = attr_map.get("rel", "").lower().split()
        if "alternate" in rel and attr_map.get("hreflang") and attr_map.get("href"):
            self.hreflangs.append({
                "hreflang": attr_map["hreflang"].strip().lower(),
                "href": attr_map["href"].strip(),
            })
        elif "canonical" in rel and attr_map.get("href"):
            self.canonical = attr_map["href"].strip()


def word_shingles(text: str, k: int = 5) -> set[tuple[str, ...]]:
    words = re.findall(r"\b\w+\b", text.lower())
    if len(words) < k:
        return {tuple(words)} if words else set()
    return {tuple(words[i : i + k]) for i in range(len(words) - k + 1)}


def jaccard(a: set[tuple[str, ...]], b: set[tuple[str, ...]]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit hreflang tags and pSEO boilerplate duplication.")
    parser.add_argument("targets", nargs="+", help="URLs, HTML files, or a directory of HTML files")
    parser.add_argument("--threshold", type=float, default=0.75, help="Duplicate similarity threshold (0-1)")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds")
    args = parser.parse_args()

    resolved_targets: list[str] = []
    for t in args.targets:
        p = Path(t)
        if p.exists() and p.is_dir():
            resolved_targets.extend(str(f) for f in sorted(p.rglob("*.html")))
        else:
            resolved_targets.append(t)

    pages_info: list[dict[str, object]] = []
    shingles_map: dict[str, set[tuple[str, ...]]] = {}

    for t in resolved_targets[:50]:
        try:
            _, final_url, html = load_target(t, args.timeout)
        except Exception as exc:
            pages_info.append({"target": t, "error": str(exc)})
            continue

        hl_parser = _HreflangParser()
        hl_parser.feed(html)
        text_parser = PageAuditParser(base_host="")
        text_parser.feed(html)
        plain = " ".join(text_parser.text_chunks)
        shingles_map[final_url] = word_shingles(plain)

        codes = [h["hreflang"] for h in hl_parser.hreflangs]
        pages_info.append({
            "target": final_url,
            "canonical": hl_parser.canonical,
            "hreflang_count": len(codes),
            "has_x_default": "x-default" in codes,
            "hreflangs": hl_parser.hreflangs,
        })

    # Pairwise pSEO boilerplate check
    urls = list(shingles_map.keys())
    high_similarity_pairs: list[dict[str, object]] = []
    for i in range(len(urls)):
        for j in range(i + 1, len(urls)):
            sim = jaccard(shingles_map[urls[i]], shingles_map[urls[j]])
            if sim >= args.threshold:
                high_similarity_pairs.append({
                    "page_a": urls[i],
                    "page_b": urls[j],
                    "similarity": round(sim, 3),
                })

    print(json.dumps({
        "pages_analyzed": len(pages_info),
        "hreflang_pages_with_x_default": sum(1 for p in pages_info if p.get("has_x_default")),
        "pseo_duplicate_pairs": high_similarity_pairs,
        "pages": pages_info,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
