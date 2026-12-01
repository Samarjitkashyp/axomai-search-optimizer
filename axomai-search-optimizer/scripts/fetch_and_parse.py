#!/usr/bin/env python3
"""Fetch a live URL or local HTML file and extract SEO, AEO, GEO, and AIO signals.

Uses only the Python standard library so anyone can run it without pip installs.
"""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


USER_AGENT = (
    "Mozilla/5.0 (compatible; AxomAISearchOptimizer/1.0; "
    "+https://github.com/axomai)"
)


class PageAuditParser(HTMLParser):
    """Extract metadata, headings, links, images, JSON-LD, and visible text."""

    def __init__(self, base_host: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base_host = base_host.lower()
        self.title: str = ""
        self.meta: dict[str, str] = {}
        self.og: dict[str, str] = {}
        self.canonical: str | None = None
        self.headings: list[dict[str, str]] = []
        self.images_total: int = 0
        self.images_missing_alt: int = 0
        self.internal_links: int = 0
        self.external_links: int = 0
        self.jsonld_raw: list[str] = []
        self.text_chunks: list[str] = []
        self.script_src_count: int = 0
        self.has_spa_root: bool = False

        self._in_title = False
        self._in_heading: str | None = None
        self._heading_buf: list[str] = []
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []
        self._skip_text_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if tag in {"script", "style", "noscript", "svg"}:
            self._skip_text_depth += 1

        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = attr_map.get("name", "").lower()
            prop = attr_map.get("property", "").lower()
            content = attr_map.get("content", "").strip()
            if name and content:
                self.meta[name] = content
            if prop.startswith("og:") and content:
                self.og[prop] = content
        elif tag == "link":
            rel = attr_map.get("rel", "").lower().split()
            if "canonical" in rel and attr_map.get("href"):
                self.canonical = attr_map["href"].strip()
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._in_heading = tag
            self._heading_buf = []
        elif tag == "img":
            self.images_total += 1
            if not attr_map.get("alt", "").strip():
                self.images_missing_alt += 1
        elif tag == "a":
            href = attr_map.get("href", "").strip()
            if href and not href.startswith(("#", "mailto:", "tel:", "javascript:")):
                parsed = urlparse(href)
                if not parsed.netloc or parsed.netloc.lower() == self.base_host:
                    self.internal_links += 1
                else:
                    self.external_links += 1
        elif tag == "script":
            if attr_map.get("src"):
                self.script_src_count += 1
            if attr_map.get("type", "").lower() == "application/ld+json":
                self._in_jsonld = True
                self._jsonld_buf = []
        elif tag == "div" and attr_map.get("id", "").lower() in {"root", "app", "__next", "__nuxt"}:
            self.has_spa_root = True

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript", "svg"} and self._skip_text_depth > 0:
            self._skip_text_depth -= 1

        if tag == "title":
            self._in_title = False
        elif tag == self._in_heading:
            text = re.sub(r"\s+", " ", "".join(self._heading_buf)).strip()
            if text:
                self.headings.append({"tag": tag.upper(), "text": text})
            self._in_heading = None
            self._heading_buf = []
        elif tag == "script" and self._in_jsonld:
            raw = "".join(self._jsonld_buf).strip()
            if raw:
                self.jsonld_raw.append(raw)
            self._in_jsonld = False
            self._jsonld_buf = []

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_heading:
            self._heading_buf.append(data)
        if self._in_jsonld:
            self._jsonld_buf.append(data)
        if self._skip_text_depth == 0:
            cleaned = data.strip()
            if cleaned:
                self.text_chunks.append(cleaned)


def load_target(target: str, timeout: int) -> tuple[int | None, str, str]:
    """Load HTML from a local file path or HTTP(S) URL."""
    path = Path(target)
    if path.exists() and path.is_file():
        return None, str(path.resolve()), path.read_text(encoding="utf-8", errors="replace")

    if not target.startswith(("http://", "https://")):
        target = "https://" + target

    req = Request(target, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return resp.status, resp.geturl(), raw


def parse_jsonld_blocks(blocks: list[str]) -> list[dict[str, object]]:
    """Validate and summarize JSON-LD blocks."""
    parsed_blocks: list[dict[str, object]] = []
    for raw in blocks:
        try:
            data = json.loads(raw)
            types: list[str] = []
            items = data if isinstance(data, list) else [data]
            for item in items:
                if isinstance(item, dict):
                    t = item.get("@type")
                    if isinstance(t, list):
                        types.extend(str(x) for x in t)
                    elif t:
                        types.append(str(t))
                    graph = item.get("@graph")
                    if isinstance(graph, list):
                        for node in graph:
                            if isinstance(node, dict) and node.get("@type"):
                                types.append(str(node["@type"]))
            parsed_blocks.append({"valid": True, "types": sorted(set(types))})
        except json.JSONDecodeError as exc:
            parsed_blocks.append({"valid": False, "error": str(exc)})
    return parsed_blocks


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a URL or local HTML file.")
    parser.add_argument("target", help="URL (https://...) or path to local HTML file")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds")
    args = parser.parse_args()

    try:
        status, final_url, html = load_target(args.target, args.timeout)
    except HTTPError as exc:
        print(json.dumps({"error": f"HTTP {exc.code}: {exc.reason}", "target": args.target}, indent=2))
        return 1
    except (URLError, OSError) as exc:
        print(json.dumps({"error": str(exc), "target": args.target}, indent=2))
        return 1

    host = urlparse(final_url).netloc
    audit = PageAuditParser(base_host=host)
    audit.feed(html)

    title = re.sub(r"\s+", " ", audit.title).strip()
    desc = audit.meta.get("description", "")
    visible_text = " ".join(audit.text_chunks)
    words = re.findall(r"\b\w+\b", visible_text)
    h1_count = sum(1 for h in audit.headings if h["tag"] == "H1")

    word_count = len(words)
    csr_risk = (
        "high"
        if (word_count < 60 and audit.script_src_count >= 2 and (audit.has_spa_root or h1_count == 0))
        else "low"
    )

    report = {
        "final_url": final_url,
        "http_status": status,
        "csr_rendering_risk": {
            "level": csr_risk,
            "spa_root_detected": audit.has_spa_root,
            "external_scripts": audit.script_src_count,
        },
        "title": {"text": title, "length": len(title)},
        "meta_description": {"text": desc, "length": len(desc)},
        "canonical": audit.canonical,
        "robots_meta": audit.meta.get("robots"),
        "viewport": audit.meta.get("viewport"),
        "open_graph_keys": sorted(audit.og.keys()),
        "headings": {
            "h1_count": h1_count,
            "total": len(audit.headings),
            "outline": audit.headings[:40],
        },
        "images": {
            "total": audit.images_total,
            "missing_alt": audit.images_missing_alt,
        },
        "links": {
            "internal": audit.internal_links,
            "external": audit.external_links,
        },
        "jsonld": parse_jsonld_blocks(audit.jsonld_raw),
        "word_count": word_count,
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
