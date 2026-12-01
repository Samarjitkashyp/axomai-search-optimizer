#!/usr/bin/env python3
"""Unified CLI entrypoint for AxomAI Search Optimizer (axomai-seo)."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys


SCRIPTS_DIR = Path(__file__).resolve().parent

COMMANDS = {
    "audit": "fetch_and_parse.py",
    "bots": "check_ai_bots.py",
    "crawl": "crawl_site.py",
    "schema": "schema_validator.py",
    "decay": "decay_monitor.py",
    "gap": "competitor_gap.py",
    "geo": "geo_probe.py",
    "gate": "ci_gate.py",
    "score": "content_scorer.py",
    "logs": "log_analyzer.py",
    "clusters": "topic_cluster.py",
    "sxo": "visual_sxo.py",
    "report": "generate_html_report.py",
    "fix": "auto_fix.py",
    "ping": "index_ping.py",
    "notify": "notify.py",
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        print("Usage: axomai-seo <command> [args...]")
        print("Commands:", ", ".join(sorted(COMMANDS.keys())))
        return 0

    cmd = sys.argv[1]
    if cmd not in COMMANDS:
        print(f"Unknown command '{cmd}'. Available: {', '.join(sorted(COMMANDS.keys()))}", file=sys.stderr)
        return 1

    script = SCRIPTS_DIR / COMMANDS[cmd]
    proc = subprocess.run([sys.executable, str(script), *sys.argv[2:]], check=False)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
