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

    print("ALL 6 EVAL SUITES PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
