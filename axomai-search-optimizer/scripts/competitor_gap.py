#!/usr/bin/env python3
"""Compare a target URL/HTML against top competitors for SEO, AEO, and GEO gaps.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
import re
import sys
from urllib.parse import urlparse

from fetch_and_parse import PageAuditParser, load_target, parse_jsonld_blocks


class _ExtraSignalsParser(HTMLParser):
    """Detect tables and question headings."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.table_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "table":
            self.table_count += 1


def inspect_page(target: str, timeout: int) -> dict[str, object]:
    """Fetch and extract comparison metrics for one URL or local HTML file."""
    try:
        status, final_url, html = load_target(target, timeout)
    except Exception as exc:
        return {"target": target, "error": str(exc)}

    host = urlparse(final_url).netloc
    audit = PageAuditParser(base_host=host)
    audit.feed(html)

    extra = _ExtraSignalsParser()
    extra.feed(html)

    text = " ".join(audit.text_chunks)
    words = re.findall(r"\b\w+\b", text)
    stats_hits = re.findall(r"\b\d+(?:\.\d+)?%", text)
    h2_h3 = [h["text"] for h in audit.headings if h["tag"] in {"H2", "H3"}]
    question_headings = [h for h in h2_h3 if h.endswith("?")]

    schema_types: list[str] = []
    for block in parse_jsonld_blocks(audit.jsonld_raw):
        if block.get("valid"):
            schema_types.extend(block.get("types", []))

    return {
        "target": final_url,
        "http_status": status,
        "title": re.sub(r"\s+", " ", audit.title).strip(),
        "word_count": len(words),
        "h2_h3_count": len(h2_h3),
        "h2_h3_sample": h2_h3[:15],
        "question_headings_count": len(question_headings),
        "table_count": extra.table_count,
        "percent_stats_count": len(stats_hits),
        "schema_types": sorted(set(schema_types)),
    }


def compute_gaps(
    yours: dict[str, object], competitors: list[dict[str, object]]
) -> dict[str, object]:
    """Compute structural, schema, and content gaps vs. valid competitors."""
    valid_comps = [c for c in competitors if "error" not in c]
    if not valid_comps or "error" in yours:
        return {"note": "Insufficient valid pages to compute gap matrix."}

    avg_words = round(sum(int(c["word_count"]) for c in valid_comps) / len(valid_comps))
    avg_tables = round(sum(int(c["table_count"]) for c in valid_comps) / len(valid_comps), 1)
    avg_q = round(sum(int(c["question_headings_count"]) for c in valid_comps) / len(valid_comps), 1)

    comp_schemas: set[str] = set()
    for c in valid_comps:
        comp_schemas.update(c.get("schema_types", []))
    your_schemas = set(yours.get("schema_types", []))

    return {
        "word_count_delta": int(yours["word_count"]) - avg_words,
        "competitor_avg_words": avg_words,
        "competitor_avg_tables": avg_tables,
        "competitor_avg_question_headings": avg_q,
        "missing_schema_types": sorted(comp_schemas - your_schemas),
        "recommendations": [
            r for r in [
                "Add comparison tables for GEO/AEO" if int(yours["table_count"]) == 0 and avg_tables >= 1 else "",
                "Add question-based H2/H3s with 40-60w answers" if int(yours["question_headings_count"]) == 0 and avg_q >= 1 else "",
                f"Add schema types used by competitors: {', '.join(sorted(comp_schemas - your_schemas))}" if (comp_schemas - your_schemas) else "",
                f"Expand depth (currently {int(yours['word_count'])}w vs competitor avg {avg_words}w)" if int(yours["word_count"]) < avg_words * 0.7 else "",
            ] if r
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Competitor SEO/AEO/GEO gap analyzer.")
    parser.add_argument("--target", required=True, help="Your URL or local HTML file")
    parser.add_argument("--competitors", nargs="+", required=True, help="1-5 competitor URLs or HTML files")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds")
    args = parser.parse_args()

    yours = inspect_page(args.target, args.timeout)
    comps = [inspect_page(c, args.timeout) for c in args.competitors[:5]]

    report = {
        "your_page": yours,
        "competitors": comps,
        "gap_analysis": compute_gaps(yours, comps),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
