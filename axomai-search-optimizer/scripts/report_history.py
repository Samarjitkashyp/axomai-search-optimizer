#!/usr/bin/env python3
"""Save 5-pillar audit snapshots and compute score/citation trend deltas.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys


def load_history(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def main() -> int:
    parser = argparse.ArgumentParser(description="Record audit scores and compute trend deltas.")
    parser.add_argument("--history-file", default=".axomai-history.json", help="Path to history JSON")
    parser.add_argument("--target", required=True, help="Audited URL or project name")
    parser.add_argument("--seo", type=int, required=True)
    parser.add_argument("--aeo", type=int, required=True)
    parser.add_argument("--geo", type=int, required=True)
    parser.add_argument("--aio", type=int, required=True)
    parser.add_argument("--sxo", type=int, required=True)
    parser.add_argument("--citation-rate", type=float, default=None, help="Optional GEO citation rate %")
    args = parser.parse_args()

    hist_path = Path(args.history_file)
    history = load_history(hist_path)

    prev = next((e for e in reversed(history) if e.get("target") == args.target), None)
    current_scores = {
        "seo": args.seo,
        "aeo": args.aeo,
        "geo": args.geo,
        "aio": args.aio,
        "sxo": args.sxo,
    }

    deltas: dict[str, int] = {}
    if prev and isinstance(prev.get("scores"), dict):
        for k, v in current_scores.items():
            if k in prev["scores"]:
                deltas[k] = v - int(prev["scores"][k])

    entry: dict[str, object] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "target": args.target,
        "scores": current_scores,
        "overall_avg": round(sum(current_scores.values()) / 5, 1),
    }
    if args.citation_rate is not None:
        entry["citation_rate_pct"] = args.citation_rate

    history.append(entry)
    hist_path.write_text(json.dumps(history, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "recorded": entry,
        "deltas_vs_previous": deltas if deltas else "first_snapshot",
        "total_snapshots": len(history),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
