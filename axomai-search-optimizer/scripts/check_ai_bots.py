#!/usr/bin/env python3
"""Check robots.txt (search + AI bots), sitemap.xml, and llms.txt for a domain.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


USER_AGENT = (
    "Mozilla/5.0 (compatible; AxomAISearchOptimizer/1.0; "
    "+https://github.com/axomai)"
)

TRACKED_BOTS = [
    "Googlebot",
    "Bingbot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "GPTBot",
    "PerplexityBot",
    "Claude-SearchBot",
    "Claude-User",
    "ClaudeBot",
    "Google-Extended",
    "Applebot",
    "CCBot",
]


def fetch_text(url: str, timeout: int) -> tuple[int, str]:
    """Fetch a URL and return (status_code, body_text)."""
    req = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        return exc.code, ""
    except (URLError, OSError):
        return 0, ""


def parse_robots_rules(robots_txt: str) -> dict[str, dict[str, list[str]]]:
    """Parse User-agent sections from robots.txt."""
    sections: dict[str, dict[str, list[str]]] = {}
    current_agents: list[str] = []

    for raw_line in robots_txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key_lower = key.lower()

        if key_lower == "user-agent":
            if current_agents and any(
                sections.get(a, {}).get("allow") or sections.get(a, {}).get("disallow")
                for a in current_agents
            ):
                current_agents = []
            agent_key = value.lower()
            current_agents.append(agent_key)
            sections.setdefault(agent_key, {"allow": [], "disallow": []})
        elif key_lower in {"allow", "disallow"} and current_agents:
            for agent in current_agents:
                sections[agent][key_lower].append(value)

    return sections


def evaluate_bot_access(
    sections: dict[str, dict[str, list[str]]], bot: str
) -> str:
    """Determine effective root access ('allowed', 'blocked', or 'partial')."""
    rules = sections.get(bot.lower()) or sections.get("*")
    if not rules:
        return "allowed (default)"

    disallows = rules.get("disallow", [])
    allows = rules.get("allow", [])

    if "/" in disallows and "/" not in allows:
        return "blocked (/)"
    if any(d for d in disallows):
        return f"partial ({len(disallows)} disallow rules)"
    return "allowed"


def extract_sitemaps(robots_txt: str) -> list[str]:
    """Extract Sitemap directives from robots.txt."""
    sitemaps: list[str] = []
    for raw_line in robots_txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if line.lower().startswith("sitemap:"):
            sitemaps.append(line.split(":", 1)[1].strip())
    return sitemaps


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check robots.txt AI-bot access, sitemap.xml, and llms.txt."
    )
    parser.add_argument("url", help="Base URL or any URL on the target domain")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds")
    args = parser.parse_args()

    target = args.url if args.url.startswith(("http://", "https://")) else "https://" + args.url
    parsed = urlparse(target)
    base = f"{parsed.scheme}://{parsed.netloc}"

    robots_status, robots_body = fetch_text(f"{base}/robots.txt", args.timeout)
    llms_status, llms_body = fetch_text(f"{base}/llms.txt", args.timeout)

    sections = parse_robots_rules(robots_body) if robots_status == 200 else {}
    sitemaps = extract_sitemaps(robots_body) if robots_status == 200 else []
    sitemap_url = sitemaps[0] if sitemaps else f"{base}/sitemap.xml"
    sitemap_status, _ = fetch_text(sitemap_url, args.timeout)

    bot_matrix = {
        bot: evaluate_bot_access(sections, bot) for bot in TRACKED_BOTS
    }

    report = {
        "base_url": base,
        "robots_txt": {
            "status": robots_status,
            "sitemaps_declared": sitemaps,
            "bot_access": bot_matrix,
        },
        "sitemap_xml": {
            "checked_url": sitemap_url,
            "status": sitemap_status,
        },
        "llms_txt": {
            "status": llms_status,
            "present": llms_status == 200 and len(llms_body.strip()) > 0,
            "preview": llms_body[:300].strip() if llms_status == 200 else "",
        },
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
