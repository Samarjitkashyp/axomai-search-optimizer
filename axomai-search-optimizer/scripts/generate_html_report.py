#!/usr/bin/env python3
"""Generate a self-contained interactive HTML dashboard for 5-pillar audit scores.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import sys


def render_html(
    target: str,
    scores: dict[str, int],
    issues: list[str],
) -> str:
    avg = round(sum(scores.values()) / max(len(scores), 1), 1)
    bars_html = ""
    for pillar, val in scores.items():
        color = "#22c55e" if val >= 80 else ("#f59e0b" if val >= 55 else "#ef4444")
        bars_html += f"""
        <div class="bar-row">
          <div class="bar-label">{escape(pillar.upper())}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{val}%;background:{color}"></div></div>
          <div class="bar-val">{val}/100</div>
        </div>"""

    issues_html = "".join(f"<li>{escape(i)}</li>" for i in issues) or "<li>No critical issues recorded.</li>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>AxomAI Search & AI Audit — {escape(target)}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; background:#0b1020; color:#e2e8f0; margin:0; padding:32px; }}
    .wrap {{ max-width:900px; margin:0 auto; }}
    .card {{ background:#131a2e; border:1px solid #24304f; border-radius:14px; padding:24px; margin-bottom:20px; }}
    h1 {{ margin:0 0 6px; font-size:24px; }}
    .sub {{ color:#94a3b8; font-size:14px; margin-bottom:20px; }}
    .avg {{ font-size:40px; font-weight:800; color:#38bdf8; }}
    .bar-row {{ display:flex; align-items:center; gap:12px; margin:12px 0; }}
    .bar-label {{ width:64px; font-weight:700; font-size:13px; }}
    .bar-track {{ flex:1; height:14px; background:#1e293b; border-radius:999px; overflow:hidden; }}
    .bar-fill {{ height:100%; border-radius:999px; transition:width .4s ease; }}
    .bar-val {{ width:64px; text-align:right; font-variant-numeric:tabular-nums; font-size:13px; }}
    ul {{ padding-left:20px; line-height:1.7; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1>AxomAI 5-Pillar Search &amp; AI Audit</h1>
      <div class="sub">Target: {escape(target)}</div>
      <div class="avg">{avg} / 100</div>
    </div>
    <div class="card">
      <h2>Pillar Scorecard</h2>
      {bars_html}
    </div>
    <div class="card">
      <h2>Prioritized Findings</h2>
      <ul>{issues_html}</ul>
    </div>
  </div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate interactive HTML audit report.")
    parser.add_argument("--target", required=True, help="Audited URL or project name")
    parser.add_argument("--seo", type=int, default=0)
    parser.add_argument("--aeo", type=int, default=0)
    parser.add_argument("--geo", type=int, default=0)
    parser.add_argument("--aio", type=int, default=0)
    parser.add_argument("--sxo", type=int, default=0)
    parser.add_argument("--issues", nargs="*", default=[], help="List of key findings")
    parser.add_argument("--out", default="axomai-report.html", help="Output HTML file path")
    args = parser.parse_args()

    scores = {"seo": args.seo, "aeo": args.aeo, "geo": args.geo, "aio": args.aio, "sxo": args.sxo}
    html = render_html(args.target, scores, args.issues)
    out_path = Path(args.out)
    out_path.write_text(html, encoding="utf-8")
    print(json.dumps({"report_path": str(out_path.resolve())}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
