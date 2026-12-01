#!/usr/bin/env python3
"""Live AI Citation & Share-of-Voice Probe (GEO) for Perplexity, OpenAI, and Gemini.

Uses only the Python standard library. Reads optional API keys from env vars:
- PERPLEXITY_API_KEY
- OPENAI_API_KEY
- GEMINI_API_KEY

If no API keys are set, outputs a structured dry-run probe plan without failing.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def post_json(url: str, payload: dict[str, object], headers: dict[str, str], timeout: int) -> dict[str, object]:
    data = json.dumps(payload).encode("utf-8")
    req = Request(url, data=data, headers={"Content-Type": "application/json", **headers})
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def query_perplexity(prompt: str, api_key: str, timeout: int) -> dict[str, object]:
    body = {
        "model": "sonar",
        "messages": [{"role": "user", "content": prompt}],
    }
    res = post_json(
        "https://api.perplexity.ai/chat/completions",
        body,
        {"Authorization": f"Bearer {api_key}"},
        timeout,
    )
    text = res.get("choices", [{}])[0].get("message", {}).get("content", "")
    citations = res.get("citations", [])
    return {"engine": "perplexity", "answer_preview": text[:300], "citations": citations}


def query_gemini(prompt: str, api_key: str, timeout: int) -> dict[str, object]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "tools": [{"google_search": {}}],
    }
    res = post_json(url, body, {}, timeout)
    cand = res.get("candidates", [{}])[0]
    parts = cand.get("content", {}).get("parts", [])
    text = " ".join(p.get("text", "") for p in parts)
    chunks = cand.get("groundingMetadata", {}).get("groundingChunks", [])
    citations = [c.get("web", {}).get("uri") for c in chunks if c.get("web", {}).get("uri")]
    return {"engine": "gemini_search", "answer_preview": text[:300], "citations": citations}


def query_openai(prompt: str, api_key: str, timeout: int) -> dict[str, object]:
    body = {
        "model": "gpt-4o-mini",
        "tools": [{"type": "web_search_preview"}],
        "input": prompt,
    }
    res = post_json(
        "https://api.openai.com/v1/responses",
        body,
        {"Authorization": f"Bearer {api_key}"},
        timeout,
    )
    text = res.get("output_text", "")
    urls = sorted(set(re.findall(r"https?://[^\s\)\"'>]+", json.dumps(res))))
    return {"engine": "openai_search", "answer_preview": text[:300], "citations": urls[:15]}


def check_domain_cited(domain: str, citations: list[str], answer_preview: str) -> bool:
    d = domain.lower().lstrip("www.")
    if any(d in c.lower() for c in citations):
        return True
    return d in answer_preview.lower()


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe AI search engines for brand/domain citations.")
    parser.add_argument("--domain", required=True, help="Your domain, e.g. example.com")
    parser.add_argument("--prompts", nargs="*", default=[], help="Target buyer/search prompts")
    parser.add_argument("--prompts-file", help="Optional text file with one prompt per line")
    parser.add_argument("--timeout", type=int, default=30, help="HTTP timeout in seconds")
    args = parser.parse_args()

    prompts = list(args.prompts)
    if args.prompts_file:
        p = Path(args.prompts_file)
        if p.exists():
            prompts.extend(line.strip() for line in p.read_text(encoding="utf-8").splitlines() if line.strip())

    if not prompts:
        print(json.dumps({"error": "Provide at least one prompt via --prompts or --prompts-file"}, indent=2))
        return 1

    pplx_key = os.environ.get("PERPLEXITY_API_KEY")
    gemini_key = os.environ.get("GEMINI_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")

    if not any([pplx_key, gemini_key, openai_key]):
        print(json.dumps({
            "mode": "dry_run",
            "domain": args.domain,
            "prompts": prompts,
            "message": "No API keys found. Set PERPLEXITY_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY to run live AI citation probes.",
        }, indent=2))
        return 0

    results: list[dict[str, object]] = []
    cited_count = 0
    total_checks = 0

    for prompt in prompts:
        prompt_runs: list[dict[str, object]] = []
        for name, key, fn in [
            ("perplexity", pplx_key, query_perplexity),
            ("gemini_search", gemini_key, query_gemini),
            ("openai_search", openai_key, query_openai),
        ]:
            if not key:
                continue
            total_checks += 1
            try:
                out = fn(prompt, key, args.timeout)
                is_cited = check_domain_cited(args.domain, out.get("citations", []), str(out.get("answer_preview", "")))
                if is_cited:
                    cited_count += 1
                out["domain_cited"] = is_cited
                prompt_runs.append(out)
            except (HTTPError, URLError, OSError) as exc:
                prompt_runs.append({"engine": name, "error": str(exc)})

        results.append({"prompt": prompt, "engines": prompt_runs})

    summary = {
        "mode": "live",
        "domain": args.domain,
        "total_engine_checks": total_checks,
        "citations_won": cited_count,
        "citation_rate_pct": round((cited_count / max(total_checks, 1)) * 100, 1),
        "results": results,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
