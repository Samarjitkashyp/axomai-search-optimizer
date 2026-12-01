#!/usr/bin/env python3
"""Strict Schema.org Rich-Results property validator for JSON-LD (supports @graph).

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import sys

from fetch_and_parse import PageAuditParser, load_target


SCHEMA_RULES: dict[str, dict[str, list[str]]] = {
    "Organization": {
        "required": ["name", "url"],
        "recommended": ["logo", "sameAs"],
    },
    "WebSite": {
        "required": ["name", "url"],
        "recommended": ["publisher"],
    },
    "Article": {
        "required": ["headline", "author", "datePublished"],
        "recommended": ["dateModified", "description", "publisher"],
    },
    "BlogPosting": {
        "required": ["headline", "author", "datePublished"],
        "recommended": ["dateModified", "description", "publisher"],
    },
    "FAQPage": {
        "required": ["mainEntity"],
        "recommended": [],
    },
    "Product": {
        "required": ["name", "offers"],
        "recommended": ["description", "image", "aggregateRating"],
    },
    "SoftwareApplication": {
        "required": ["name", "applicationCategory"],
        "recommended": ["operatingSystem", "offers"],
    },
    "HowTo": {
        "required": ["name", "step"],
        "recommended": ["totalTime", "description"],
    },
}


def extract_nodes(data: object) -> list[dict[str, object]]:
    nodes: list[dict[str, object]] = []
    items = data if isinstance(data, list) else [data]
    for item in items:
        if not isinstance(item, dict):
            continue
        if isinstance(item.get("@graph"), list):
            for g in item["@graph"]:
                if isinstance(g, dict):
                    nodes.append(g)
        else:
            nodes.append(item)
    return nodes


def validate_node(node: dict[str, object]) -> dict[str, object]:
    raw_type = node.get("@type", "Unknown")
    types = raw_type if isinstance(raw_type, list) else [str(raw_type)]
    missing_req: list[str] = []
    missing_rec: list[str] = []

    for t in types:
        rules = SCHEMA_RULES.get(str(t))
        if not rules:
            continue
        for field in rules["required"]:
            if not node.get(field):
                missing_req.append(f"{t}.{field}")
        for field in rules["recommended"]:
            if not node.get(field):
                missing_rec.append(f"{t}.{field}")

        if str(t) == "FAQPage" and isinstance(node.get("mainEntity"), list):
            for idx, q in enumerate(node["mainEntity"]):
                if not isinstance(q, dict) or not q.get("name") or not q.get("acceptedAnswer"):
                    missing_req.append(f"FAQPage.mainEntity[{idx}] (needs name + acceptedAnswer)")

    return {
        "types": types,
        "valid_rich_result": len(missing_req) == 0,
        "missing_required": missing_req,
        "missing_recommended": missing_rec,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate JSON-LD Schema.org required/recommended properties.")
    parser.add_argument("target", help="URL, local HTML file, or standalone .json/.jsonld file")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds")
    args = parser.parse_args()

    try:
        _, final_url, content = load_target(args.target, args.timeout)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1

    raw_blocks: list[str] = []
    if args.target.lower().endswith((".json", ".jsonld")):
        raw_blocks = [content]
    else:
        p = PageAuditParser(base_host="")
        p.feed(content)
        raw_blocks = p.jsonld_raw

    results: list[dict[str, object]] = []
    parse_errors: list[str] = []
    for idx, raw in enumerate(raw_blocks):
        try:
            parsed = json.loads(raw)
            for node in extract_nodes(parsed):
                results.append(validate_node(node))
        except json.JSONDecodeError as exc:
            parse_errors.append(f"Block #{idx + 1}: {exc}")

    all_valid = len(parse_errors) == 0 and all(r["valid_rich_result"] for r in results)
    print(json.dumps({
        "target": final_url,
        "blocks_found": len(raw_blocks),
        "nodes_validated": len(results),
        "all_valid_rich_results": all_valid,
        "parse_errors": parse_errors,
        "nodes": results,
    }, indent=2, ensure_ascii=False))
    return 0 if all_valid else 1


if __name__ == "__main__":
    sys.exit(main())
