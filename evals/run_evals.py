#!/usr/bin/env python3
"""Automated eval suite for AxomAI Search Optimizer scripts.

Runs deterministic checks against local fixtures in evals/fixtures/.
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "axomai-search-optimizer" / "scripts"
FIXTURES = ROOT / "evals" / "fixtures"


def run_json(script: str, args: list[str], expect_code: int = 0) -> dict[str, object]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == expect_code, (
        f"{script} exited {proc.returncode} (expected {expect_code}): {proc.stderr}\n{proc.stdout}"
    )
    return json.loads(proc.stdout)


def main() -> int:
    # 1. broken-spa.html must trigger high CSR risk and fail ci_gate.py
    spa = run_json("fetch_and_parse.py", [str(FIXTURES / "broken-spa.html")])
    assert spa["csr_rendering_risk"]["level"] == "high", "Expected high CSR risk for broken-spa.html"
    assert spa["headings"]["h1_count"] == 0, "Expected 0 H1s for broken-spa.html"

    gate_fail = run_json("ci_gate.py", [str(FIXTURES / "broken-spa.html")], expect_code=1)
    assert gate_fail["passed"] is False, "ci_gate should fail on broken-spa.html"

    # 2. optimized-saas.html must pass ci_gate.py and show low CSR risk + valid JSON-LD
    saas = run_json("fetch_and_parse.py", [str(FIXTURES / "optimized-saas.html")])
    assert saas["csr_rendering_risk"]["level"] == "low", "Expected low CSR risk for optimized-saas.html"
    assert saas["jsonld"][0]["valid"] is True, "Expected valid JSON-LD on optimized-saas.html"

    gate_pass = run_json("ci_gate.py", [str(FIXTURES / "optimized-saas.html")], expect_code=0)
    assert gate_pass["passed"] is True, "ci_gate should pass on optimized-saas.html"

    # 3. ai-fluff-blog.md must flag fluff phrases in content_scorer.py
    fluff = run_json("content_scorer.py", [str(FIXTURES / "ai-fluff-blog.md")])
    assert len(fluff["aio"]["fluff_phrases_detected"]) >= 3, "Expected >=3 fluff phrases detected"

    # 4. competitor_gap.py must detect missing table/schema on broken-spa vs optimized-saas
    gap = run_json(
        "competitor_gap.py",
        ["--target", str(FIXTURES / "broken-spa.html"), "--competitors", str(FIXTURES / "optimized-saas.html")],
    )
    assert "FAQPage" in gap["gap_analysis"]["missing_schema_types"], "Expected FAQPage in missing_schema_types"

    # 5. pseo_hreflang_audit.py runs cleanly on fixtures
    pseo = run_json("pseo_hreflang_audit.py", [str(FIXTURES / "broken-spa.html"), str(FIXTURES / "optimized-saas.html")])
    assert pseo["pages_analyzed"] == 2, "Expected 2 pages analyzed"

    # 6. generate_llms_full.py generates llms.txt & llms-full.txt in a temp dir
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "generate_llms_full.py"),
                str(FIXTURES),
                "--out-dir",
                tmp,
                "--base-url",
                "https://example.com",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"generate_llms_full.py failed: {proc.stderr}"
        assert (Path(tmp) / "llms.txt").exists(), "llms.txt not created"
        assert (Path(tmp) / "llms-full.txt").exists(), "llms-full.txt not created"

    # 7. log_analyzer.py detects bots and 404 waste
    logs = run_json("log_analyzer.py", [str(FIXTURES / "sample-access.log")])
    assert logs["total_bot_hits"] == 4, "Expected 4 bot hits in sample-access.log"
    assert logs["crawl_budget_waste_paths"][0][0] == "/old-docs", "Expected /old-docs in waste paths"

    # 8. topic_cluster.py clusters fixtures
    clusters = run_json("topic_cluster.py", [str(FIXTURES)])
    assert clusters["total_pages"] >= 2, "Expected >=2 pages clustered"

    # 9. visual_sxo.py runs static check cleanly
    sxo = run_json("visual_sxo.py", [str(FIXTURES / "optimized-saas.html")])
    assert sxo["static_sxo"]["has_mobile_viewport_meta"] is True, "Expected mobile viewport meta"

    # 10. report_history.py + generate_html_report.py
    with tempfile.TemporaryDirectory() as tmp:
        hist_file = str(Path(tmp) / "history.json")
        r1 = run_json(
            "report_history.py",
            ["--history-file", hist_file, "--target", "https://example.com", "--seo", "80", "--aeo", "70", "--geo", "65", "--aio", "85", "--sxo", "75"],
        )
        assert r1["deltas_vs_previous"] == "first_snapshot"
        r2 = run_json(
            "report_history.py",
            ["--history-file", hist_file, "--target", "https://example.com", "--seo", "90", "--aeo", "80", "--geo", "75", "--aio", "85", "--sxo", "80"],
        )
        assert r2["deltas_vs_previous"]["seo"] == 10

        html_out = Path(tmp) / "report.html"
        rep = run_json(
            "generate_html_report.py",
            ["--target", "https://example.com", "--seo", "90", "--aeo", "80", "--geo", "75", "--aio", "85", "--sxo", "80", "--out", str(html_out)],
        )
        assert Path(rep["report_path"]).exists(), "HTML report not created"

    # 11. MCP server initialize + tools/list handshake
    mcp_path = ROOT / "axomai-search-optimizer" / "mcp" / "axomai_mcp.py"
    mcp_input = (
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n"
        + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}) + "\n"
    )
    mcp_proc = subprocess.run(
        [sys.executable, str(mcp_path)],
        input=mcp_input,
        capture_output=True,
        text=True,
        check=False,
    )
    assert mcp_proc.returncode == 0, f"MCP server failed: {mcp_proc.stderr}"
    lines = [json.loads(line) for line in mcp_proc.stdout.strip().splitlines()]
    assert len(lines[1]["result"]["tools"]) == 6, "Expected 6 MCP tools"

    # 12. schema_validator.py validates @graph JSON-LD on optimized-saas.html
    sch = run_json("schema_validator.py", [str(FIXTURES / "optimized-saas.html")])
    assert sch["all_valid_rich_results"] is True, "Expected valid rich results on optimized-saas.html"

    # 13. decay_monitor.py runs cleanly
    dec = run_json("decay_monitor.py", [str(FIXTURES / "ai-fluff-blog.md")])
    assert dec["freshness_status"] == "needs_refresh", "Expected needs_refresh on blog without modified date"

    # 14. Multilingual content_scorer.py --lang hi + axomai_cli.py --help
    hi_res = run_json("content_scorer.py", [str(FIXTURES / "ai-fluff-blog.md"), "--lang", "hi"])
    assert hi_res["lang"] == "hi", "Expected lang=hi"
    cli_proc = subprocess.run([sys.executable, str(SCRIPTS / "axomai_cli.py"), "--help"], capture_output=True, text=True, check=False)
    assert cli_proc.returncode == 0, "axomai_cli.py --help failed"

    # 15. auto_fix.py patches a temp copy of broken-spa.html
    with tempfile.TemporaryDirectory() as tmp:
        tmp_html = Path(tmp) / "spa.html"
        tmp_html.write_text((FIXTURES / "broken-spa.html").read_text(encoding="utf-8"), encoding="utf-8")
        fix = run_json(
            "auto_fix.py",
            [str(tmp_html), "--viewport", "--description", "Test description", "--canonical", "https://example.com/", "--apply"],
        )
        assert fix["mode"] == "applied" and len(fix["changes"]) == 3, "Expected 3 applied fixes"
        patched_text = tmp_html.read_text(encoding="utf-8")
        assert "Test description" in patched_text and "https://example.com/" in patched_text

    # 16. index_ping.py --dry-run
    ping = run_json(
        "index_ping.py",
        ["--host", "example.com", "--key", "testkey123", "--urls", "https://example.com/", "--dry-run"],
    )
    assert ping["mode"] == "dry_run" and ping["payload"]["host"] == "example.com"

    # 17. notify.py --dry-run
    note = run_json(
        "notify.py",
        ["--title", "Test Alert", "--message", "Score 95/100", "--dry-run"],
    )
    assert note["mode"] == "dry_run" and "Test Alert" in note["payload"]["text"]

    print("ALL 17 EVAL SUITES PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
