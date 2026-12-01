#!/usr/bin/env python3
"""Analyze Nginx/Apache/JSONL server access logs for AI & Search bot behavior.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys


BOT_PATTERNS = [
    "OAI-SearchBot",
    "ChatGPT-User",
    "GPTBot",
    "PerplexityBot",
    "Claude-SearchBot",
    "Claude-User",
    "ClaudeBot",
    "Googlebot",
    "Google-Extended",
    "Bingbot",
    "Applebot",
]

CLF_RE = re.compile(
    r'^\S+\s+\S+\s+\S+\s+\[[^\]]+\]\s+"[A-Z]+\s+(\S+)[^"]*"\s+(\d{3})\s+\S+(?:\s+"[^"]*"\s+"([^"]*)")?'
)


def detect_bot(ua: str) -> str | None:
    ua_lower = ua.lower()
    for bot in BOT_PATTERNS:
        if bot.lower() in ua_lower:
            return bot
    return None


def parse_log_line(line: str) -> tuple[str, int, str] | None:
    """Return (path, status, user_agent) from CLF or JSONL log line."""
    line = line.strip()
    if not line:
        return None
    if line.startswith("{"):
        try:
            obj = json.loads(line)
            path = str(obj.get("path") or obj.get("url") or obj.get("request_uri") or "/")
            status = int(obj.get("status") or obj.get("statusCode") or 0)
            ua = str(obj.get("user_agent") or obj.get("userAgent") or obj.get("ua") or "")
            return path, status, ua
        except Exception:
            return None

    m = CLF_RE.match(line)
    if not m:
        return None
    return m.group(1), int(m.group(2)), m.group(3) or ""


def analyze_logs(log_path: Path) -> dict[str, object]:
    bot_hits: Counter[str] = Counter()
    bot_status: dict[str, Counter[int]] = defaultdict(Counter)
    bot_top_paths: dict[str, Counter[str]] = defaultdict(Counter)
    wasted_404_urls: Counter[str] = Counter()
    total_lines = 0

    with log_path.open("r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            total_lines += 1
            parsed = parse_log_line(raw)
            if not parsed:
                continue
            path, status, ua = parsed
            bot = detect_bot(ua)
            if not bot:
                continue
            bot_hits[bot] += 1
            bot_status[bot][status] += 1
            bot_top_paths[bot][path] += 1
            if status in {404, 410, 429} or status >= 500:
                wasted_404_urls[path] += 1

    return {
        "log_file": str(log_path),
        "total_lines_scanned": total_lines,
        "total_bot_hits": sum(bot_hits.values()),
        "bots": {
            bot: {
                "hits": count,
                "status_breakdown": dict(bot_status[bot]),
                "top_paths": bot_top_paths[bot].most_common(5),
            }
            for bot, count in bot_hits.most_common()
        },
        "crawl_budget_waste_paths": wasted_404_urls.most_common(10),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze server logs for AI & search bots.")
    parser.add_argument("log_file", help="Path to Nginx/Apache access.log or JSONL log file")
    args = parser.parse_args()

    path = Path(args.log_file)
    if not path.exists() or not path.is_file():
        print(json.dumps({"error": f"Log file not found: {path}"}, indent=2))
        return 1

    print(json.dumps(analyze_logs(path), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
