#!/usr/bin/env python3
"""Zero-dependency stdio JSON-RPC 2.0 MCP Server for AxomAI Search Optimizer.

Exposes audit_url, check_ai_bots, crawl_site, competitor_gap, probe_geo, and analyze_logs.
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys


SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"

TOOLS = [
    {
        "name": "audit_url",
        "description": "Fetch a URL or local HTML file and extract SEO, AEO, GEO, AIO, and CSR signals.",
        "inputSchema": {
            "type": "object",
            "properties": {"target": {"type": "string"}},
            "required": ["target"],
        },
    },
    {
        "name": "check_ai_bots",
        "description": "Check robots.txt AI-bot access, sitemap.xml, and llms.txt for a domain.",
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"],
        },
    },
    {
        "name": "crawl_site",
        "description": "Run a polite BFS site-wide crawl for orphan pages, 404s, and duplicate titles.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "max_pages": {"type": "integer", "default": 20},
            },
            "required": ["url"],
        },
    },
    {
        "name": "competitor_gap",
        "description": "Compare a target URL against competitor URLs for SEO/AEO/GEO gaps.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string"},
                "competitors": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["target", "competitors"],
        },
    },
    {
        "name": "probe_geo",
        "description": "Probe Perplexity, Gemini Search, and OpenAI Search for brand citations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {"type": "string"},
                "prompts": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["domain", "prompts"],
        },
    },
    {
        "name": "analyze_logs",
        "description": "Analyze server access logs for AI & search bot crawl behavior.",
        "inputSchema": {
            "type": "object",
            "properties": {"log_file": {"type": "string"}},
            "required": ["log_file"],
        },
    },
]


def run_script(script_name: str, cli_args: list[str]) -> str:
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script_name), *cli_args],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.stdout if proc.returncode == 0 else (proc.stdout + "\n" + proc.stderr).strip()


def handle_tool_call(name: str, args: dict[str, object]) -> str:
    if name == "audit_url":
        return run_script("fetch_and_parse.py", [str(args["target"])])
    if name == "check_ai_bots":
        return run_script("check_ai_bots.py", [str(args["url"])])
    if name == "crawl_site":
        return run_script("crawl_site.py", [str(args["url"]), "--max-pages", str(args.get("max_pages", 20))])
    if name == "competitor_gap":
        comps = [str(c) for c in args.get("competitors", [])]
        return run_script("competitor_gap.py", ["--target", str(args["target"]), "--competitors", *comps])
    if name == "probe_geo":
        prompts = [str(p) for p in args.get("prompts", [])]
        return run_script("geo_probe.py", ["--domain", str(args["domain"]), "--prompts", *prompts])
    if name == "analyze_logs":
        return run_script("log_analyzer.py", [str(args["log_file"])])
    raise ValueError(f"Unknown tool: {name}")


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        req = json.loads(line)
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        if method == "initialize":
            res = {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "axomai-search-optimizer", "version": "4.0.0"},
            }
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            res = {"tools": TOOLS}
        elif method == "tools/call":
            tool_name = params.get("name", "")
            tool_args = params.get("arguments", {})
            try:
                text = handle_tool_call(tool_name, tool_args)
                res = {"content": [{"type": "text", "text": text}]}
            except Exception as exc:
                res = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
        else:
            res = {}

        if req_id is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": req_id, "result": res}) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
