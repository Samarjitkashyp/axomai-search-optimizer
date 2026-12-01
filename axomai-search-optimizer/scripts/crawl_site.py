#!/usr/bin/env python3
"""Polite BFS site-wide crawler for internal link graph, duplicates, and 404s.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
from html.parser import HTMLParser
import json
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.request import Request, urlopen


USER_AGENT = (
    "Mozilla/5.0 (compatible; AxomAISearchOptimizer/2.0; "
    "+https://github.com/axomai)"
)

SKIP_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico",
    ".css", ".js", ".pdf", ".zip", ".xml", ".json", ".woff", ".woff2",
}


class MiniPageParser(HTMLParser):
    """Extract title, meta description, H1 count, and internal hrefs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = ""
        self.h1_count = 0
        self.hrefs: list[str] = []
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        elif tag == "meta" and attr_map.get("name", "").lower() == "description":
            self.description = attr_map.get("content", "").strip()
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a" and attr_map.get("href"):
            self.hrefs.append(attr_map["href"].strip())

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data


def normalize_url(base: str, href: str, root_host: str) -> str | None:
    """Resolve and normalize an internal HTTP(S) URL without fragments."""
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return None
    joined, _ = urldefrag(urljoin(base, href))
    parsed = urlparse(joined)
    if parsed.scheme not in {"http", "https"}:
        return None
    if parsed.netloc.lower() != root_host.lower():
        return None
    path_lower = parsed.path.lower()
    if any(path_lower.endswith(ext) for ext in SKIP_EXTS):
        return None
    clean_path = parsed.path or "/"
    return f"{parsed.scheme}://{parsed.netloc}{clean_path}" + (f"?{parsed.query}" if parsed.query else "")


def fetch_page(url: str, timeout: int) -> tuple[int, str, str]:
    """Fetch HTML page; return (status, final_url, body)."""
    req = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=timeout) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "text/html" not in ctype:
                return resp.status, resp.geturl(), ""
            return resp.status, resp.geturl(), resp.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        return exc.code, url, ""
    except (URLError, OSError):
        return 0, url, ""


def crawl(seed_url: str, max_pages: int, delay: float, timeout: int) -> dict[str, object]:
    """Run polite BFS crawl and compute link graph + SEO/cannibalization issues."""
    if not seed_url.startswith(("http://", "https://")):
        seed_url = "https://" + seed_url
    parsed_seed = urlparse(seed_url)
    root_host = parsed_seed.netloc
    start_url = normalize_url(seed_url, seed_url, root_host) or seed_url

    queue: deque[tuple[str, int]] = deque([(start_url, 0)])
    visited: set[str] = set()
    pages: dict[str, dict[str, object]] = {}
    inbound_links: dict[str, set[str]] = defaultdict(set)
    title_map: dict[str, list[str]] = defaultdict(list)
    desc_map: dict[str, list[str]] = defaultdict(list)

    while queue and len(visited) < max_pages:
        url, depth = queue.popleft()
        if url in visited:
            continue
        visited.add(url)

        status, final_url, html = fetch_page(url, timeout)
        parser = MiniPageParser()
        if html:
            parser.feed(html)

        title = re.sub(r"\s+", " ", parser.title).strip()
        if title:
            title_map[title].append(url)
        if parser.description:
            desc_map[parser.description].append(url)

        out_links: list[str] = []
        for href in parser.hrefs:
            target = normalize_url(final_url, href, root_host)
            if target:
                out_links.append(target)
                inbound_links[target].add(url)
                if target not in visited:
                    queue.append((target, depth + 1))

        pages[url] = {
            "status": status,
            "redirected_to": final_url if final_url != url else None,
            "depth": depth,
            "title": title,
            "h1_count": parser.h1_count,
            "outbound_internal": len(set(out_links)),
        }
        if delay > 0 and queue:
            time.sleep(delay)

    broken = [u for u, info in pages.items() if int(info["status"]) == 0 or int(info["status"]) >= 400]
    missing_h1 = [u for u, info in pages.items() if info["status"] == 200 and info["h1_count"] == 0]
    orphans = [u for u in pages if u != start_url and len(inbound_links.get(u, set())) == 0]
    dup_titles = {t: urls for t, urls in title_map.items() if len(urls) > 1}
    dup_descs = {d: urls for d, urls in desc_map.items() if len(urls) > 1}

    return {
        "seed_url": start_url,
        "pages_crawled": len(pages),
        "broken_urls": broken,
        "missing_h1_urls": missing_h1,
        "orphan_urls": orphans,
        "duplicate_titles": dup_titles,
        "duplicate_descriptions": dup_descs,
        "pages": pages,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Site-wide SEO/link-graph crawler.")
    parser.add_argument("url", help="Seed URL (e.g. https://example.com)")
    parser.add_argument("--max-pages", type=int, default=30, help="Max pages to crawl (default: 30)")
    parser.add_argument("--delay", type=float, default=0.2, help="Delay between requests in seconds")
    parser.add_argument("--timeout", type=int, default=12, help="HTTP timeout in seconds")
    args = parser.parse_args()

    result = crawl(args.url, max_pages=args.max_pages, delay=args.delay, timeout=args.timeout)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
