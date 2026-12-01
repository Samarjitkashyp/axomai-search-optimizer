<div align="center">

# AxomAI Search Optimizer

**An open-source, 5-pillar AI Agent Skill for Search & AI Discovery**  
**SEO · AEO · GEO · AIO · SXO**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-success)](#deterministic-audit-scripts)
[![Agent Standard](https://img.shields.io/badge/Agent%20Skill-SKILL.md%20Standard-8A2BE2)](./axomai-search-optimizer/SKILL.md)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Audit%20Dashboard-0EA5E9?logo=githubpages&logoColor=white)](https://samarjitkashyp.github.io/axomai-search-optimizer/)

*Audit, score, and optimize websites, codebases, and content drafts for Google Search, Featured Snippets, ChatGPT Search, Perplexity, Google AI Overviews, and Claude.*

</div>

---

## Overview

Modern organic discovery is no longer just blue links. **AxomAI Search Optimizer** equips AI coding agents (Antigravity, Claude Code, Cursor, Codex, and compatible `.agents/skills` runners) with a structured, deterministic workflow across **five complementary disciplines**:

| Pillar | Full Name | Target Surfaces | What the Skill Audits & Generates |
| :--- | :--- | :--- | :--- |
| **SEO** | Search Engine Optimization | Google, Bing | Technical crawlability, canonicals, `sitemap.xml`, metadata, heading hierarchy, internal links, connected `@graph` `JSON-LD` |
| **AEO** | Answer Engine Optimization | Featured Snippets, PAA, Voice | 40–60 word direct answer blocks, question-mapped headings, numbered/table snippets, `FAQPage` & `HowTo` schema |
| **GEO** | Generative Engine Optimization | ChatGPT Search, Perplexity, AI Overviews, Claude | Entity clarity, verifiable stats/citations, comparison matrices, original information gain, quotable takeaways |
| **AIO** | AI Optimization | AI Crawlers & RAG Agents | `robots.txt` policies (`OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`, `GPTBot`), `/llms.txt` & `/llms-full.txt`, **CSR/SPA invisibility detection**, E-E-A-T |
| **SXO** | Search Experience Optimization | Human Visitors & Conversions | Search intent alignment, 5-second above-the-fold clarity, scannability, trust proof, outcome-driven CTAs |

---

## Key Capabilities

- **Progressive Disclosure Architecture:** Minimal metadata overhead at startup; deep pillar playbooks and framework guides load only when needed.
- **Zero-Dependency Deterministic Tooling:** 7 Python standard-library scripts measure real HTML, headers, bot rules, Core Web Vitals, and link graphs—eliminating LLM guesswork.
- **3 Input Modes:** Works seamlessly on **Live URLs**, **Local Codebases** (Next.js App Router, Astro, static HTML, Markdown), and **Raw Content Drafts**.
- **CI/CD Quality Gate:** Drop-in `ci_gate.py` script prevents accidental `noindex`, missing `<h1>`, oversized `<title>`, broken `JSON-LD`, or CSR-only shells from shipping to production.

---

## Quick Start (Installation)

### One-Line Install (Fastest)

**Windows (PowerShell):**
```powershell
irm https://raw.githubusercontent.com/Samarjitkashyp/axomai-search-optimizer/main/install.ps1 | iex
```
*(Add `-Global` after downloading to install into `~/.gemini/config/skills/`)*

**macOS / Linux:**
```bash
curl -fsSL https://raw.githubusercontent.com/Samarjitkashyp/axomai-search-optimizer/main/install.sh | sh
```
*(Pass `--global` to install into `~/.gemini/config/skills/`)*

### Manual Project-Level Install

Clone the repository and copy `axomai-search-optimizer` into your project's `.agents/skills/` directory so every contributor and AI agent in the repo gets it automatically.

**Windows (PowerShell):**
```powershell
git clone https://github.com/Samarjitkashyp/axomai-search-optimizer.git
New-Item -ItemType Directory -Force -Path ".agents/skills"
Copy-Item -Recurse "axomai-search-optimizer/axomai-search-optimizer" ".agents/skills/"
```

**macOS / Linux:**
```bash
git clone https://github.com/Samarjitkashyp/axomai-search-optimizer.git
mkdir -p .agents/skills
cp -r axomai-search-optimizer/axomai-search-optimizer .agents/skills/
```

### Option 2: Global Install (Use Across All Projects)

Copy the `axomai-search-optimizer/` skill folder into your global agent skills directory:
- **Antigravity:** `~/.gemini/config/skills/axomai-search-optimizer`

---

## How It Works

```text
User Prompt (URL / Local Codebase / Draft)
        │
        ▼
[1] SKILL.md Intent Router (Quick Fix vs. Full 5-Pillar Audit)
        │
        ├──► Mode A (Codebase) ──► Inspect routes/metadata + Framework Playbooks
        ├──► Mode B (Live URL) ──► Run Python Scripts (HTML, Bots, Crawl, CWV)
        └──► Mode C (Draft)    ──► Run content_scorer.py (AEO, GEO, AIO, SXO)
        │
        ▼
[2] Load Relevant References (01-seo .. 05-sxo, nextjs/astro)
        │
        ▼
[3] Deliver Scorecard (0-100) + Prioritized Fixes + Ready-to-Paste/Commit Code
```

---

## Deterministic Audit Scripts

All scripts require **Python 3.10+** and use **only the Python standard library** (no `pip install` required).

| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| `fetch_and_parse.py` | Extracts HTTP status, **CSR/SPA risk**, title, meta, canonical, OG tags, headings, image `alt`, links, `JSON-LD`, and word count | `python axomai-search-optimizer/scripts/fetch_and_parse.py https://example.com` |
| `check_ai_bots.py` | Audits `robots.txt` for search + AI bots (`OAI-SearchBot`, `GPTBot`, `PerplexityBot`, `ClaudeBot`), `sitemap.xml`, and `llms.txt` | `python axomai-search-optimizer/scripts/check_ai_bots.py https://example.com` |
| `crawl_site.py` | Polite BFS site-wide crawler detecting **orphan pages**, **404s**, **duplicate titles/descriptions**, and **missing H1s** | `python axomai-search-optimizer/scripts/crawl_site.py https://example.com --max-pages 30` |
| `pagespeed_check.py` | Fetches Core Web Vitals (`LCP`, `CLS`, `TBT`) & Lighthouse scores via Google PageSpeed API (optional `PSI_API_KEY` env var) | `python axomai-search-optimizer/scripts/pagespeed_check.py https://example.com --strategy mobile` |
| `content_scorer.py` | Scores `.md`, `.txt`, or `.html` for readability, question headings, 40–60w answer blocks, tables, stats, and AI fluff | `python axomai-search-optimizer/scripts/content_scorer.py path/to/article.md` |
| `generate_llms_full.py` | Compiles local `.md`/`.mdx`/`.txt` documentation into `/llms.txt` and `/llms-full.txt` | `python axomai-search-optimizer/scripts/generate_llms_full.py ./docs --base-url https://example.com` |
| `ci_gate.py` | Fails CI builds on `noindex`, missing/multiple `<h1>`, `>65` char `<title>`, invalid `JSON-LD`, or CSR-only shells | `python axomai-search-optimizer/scripts/ci_gate.py ./dist` |
| `competitor_gap.py` | Compares your page vs. 1–5 competitors for word depth, tables, question headings, and missing schema types | `python axomai-search-optimizer/scripts/competitor_gap.py --target https://example.com --competitors https://comp1.com` |
| `geo_probe.py` | Probes Perplexity, Gemini Search, & OpenAI Search for live brand citations & share-of-voice (supports dry-run) | `python axomai-search-optimizer/scripts/geo_probe.py --domain example.com --prompts "best analytics tool"` |
| `render_diff.py` | Compares Raw HTTP HTML vs. JS-Rendered DOM (Playwright/Chrome/Edge) to measure AI-crawler invisibility % | `python axomai-search-optimizer/scripts/render_diff.py https://example.com` |
| `pseo_hreflang_audit.py` | Validates `hreflang` / `x-default` tags and detects pSEO duplicate boilerplate (>75% similarity) | `python axomai-search-optimizer/scripts/pseo_hreflang_audit.py ./dist` |
| `log_analyzer.py` | Parses Nginx/Apache/JSONL access logs for AI & search bot hits and 404/5xx crawl-budget waste | `python axomai-search-optimizer/scripts/log_analyzer.py ./access.log` |
| `topic_cluster.py` | Groups pages/docs into topic hubs and flags missing pillar pages | `python axomai-search-optimizer/scripts/topic_cluster.py ./docs` |
| `visual_sxo.py` | Audits Desktop (1440×900) & Mobile (390×844) above-the-fold CTAs, overflow, and screenshots | `python axomai-search-optimizer/scripts/visual_sxo.py https://example.com` |
| `report_history.py` | Tracks 5-pillar score & citation-rate deltas over time in `.axomai-history.json` | `python axomai-search-optimizer/scripts/report_history.py --target https://example.com --seo 90 --aeo 80 --geo 75 --aio 85 --sxo 80` |
| `generate_html_report.py` | Generates a self-contained interactive HTML audit dashboard (`axomai-report.html`) | `python axomai-search-optimizer/scripts/generate_html_report.py --target https://example.com --seo 90 --aeo 80 --geo 75 --aio 85 --sxo 80` |
| `schema_validator.py` | Validates Schema.org required & recommended Rich-Result properties (`Article`, `FAQPage`, `Product`, `@graph`) | `python axomai-search-optimizer/scripts/schema_validator.py https://example.com` |
| `decay_monitor.py` | Detects stale years, missing `dateModified`, and broken outbound citations (`--check-links`) | `python axomai-search-optimizer/scripts/decay_monitor.py https://example.com --check-links` |
| `auto_fix.py` | Safely patches HTML files with missing viewport, meta description, canonical, and JSON-LD (`--apply`) | `python axomai-search-optimizer/scripts/auto_fix.py ./dist/index.html --viewport --apply` |
| `index_ping.py` | Submits new/updated URLs to **IndexNow** for rapid search & AI index discovery | `python axomai-search-optimizer/scripts/index_ping.py --host example.com --key <KEY> --urls https://example.com/` |
| `notify.py` | Sends audit/regression alerts to **Slack**, **Discord**, or custom JSON webhooks | `python axomai-search-optimizer/scripts/notify.py --title "SEO Alert" --message "Score 92/100"` |

### Standalone CLI (`pip install`)

Install as a standalone `axomai-seo` CLI from GitHub:

```bash
pip install "git+https://github.com/Samarjitkashyp/axomai-search-optimizer.git"
axomai-seo audit https://example.com
axomai-seo schema https://example.com
```

### IndexNow Setup (`index_ping.py`)

Before pinging `api.indexnow.org`, host a plain-text verification file at your site root:
1. Generate a random key (e.g., `a1b2c3d4e5f67890`).
2. Host `https://example.com/a1b2c3d4e5f67890.txt` containing only `a1b2c3d4e5f67890`.
3. Test with `--dry-run` first, then run without it to notify Bing, DuckDuckGo, Yandex, and ChatGPT Search ecosystems.

---

## MCP Server Mode (Optional)

Run AxomAI Search Optimizer as a native stdio **MCP Server** (`audit_url`, `check_ai_bots`, `crawl_site`, `competitor_gap`, `probe_geo`, `analyze_logs`):

```json
{
  "mcpServers": {
    "axomai-search-optimizer": {
      "command": "python",
      "args": [".agents/skills/axomai-search-optimizer/mcp/axomai_mcp.py"]
    }
  }
}
```

---

## CI/CD Integration (GitHub Actions)

Add automated SEO & AI-readiness checks to every Pull Request:

```yaml
name: SEO & AI-Readiness Gate
on: [pull_request]

jobs:
  seo-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      # Replace ./dist with your built HTML output directory
      - run: python .agents/skills/axomai-search-optimizer/scripts/ci_gate.py ./dist
      - name: Notify Slack/Discord on SEO Regression
        if: failure()
        env:
          AXOMAI_WEBHOOK_URL: ${{ secrets.AXOMAI_WEBHOOK_URL }}
        run: |
          python .agents/skills/axomai-search-optimizer/scripts/notify.py \
            --title "SEO/AI Gate Failed" \
            --message "Critical regression detected on PR #${{ github.event.pull_request.number }}"
```

---

## Example Prompts

Once installed, trigger the skill naturally in your AI agent:

- *"Run a full 5-pillar SEO, AEO, GEO, AIO, and SXO audit on `https://example.com`."*
- *"Check if my `robots.txt` blocks `PerplexityBot` or `OAI-SearchBot`, and generate `/llms.txt` and `/llms-full.txt` from `./docs`."*
- *"Audit my Next.js App Router project in this workspace and add connected `@graph` JSON-LD + `generateMetadata`."*
- *"Rewrite this landing page copy so it wins Featured Snippets (AEO), gets cited by Perplexity (GEO), and improves above-the-fold conversion (SXO)."*

---

## Repository Structure

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── pyproject.toml                             # Standalone CLI packaging (axomai-seo)
├── install.ps1                                # Windows PowerShell one-line installer
├── install.sh                                 # macOS/Linux one-line installer
├── evals/                                     # Automated benchmark & regression suite
│   ├── run_evals.py
│   └── fixtures/
├── .github/workflows/
│   └── weekly-seo-geo-audit.yml               # Weekly evals & optional llms.txt Auto-PR
├── docs/
│   └── index.html                             # Sample interactive audit dashboard (GitHub Pages ready)
└── axomai-search-optimizer/
    ├── SKILL.md                               # Main skill entrypoint & workflow router
    ├── .claude-plugin/plugin.json             # Plugin manifest for bundle installation
    ├── mcp/                                   # Zero-dependency stdio MCP server
    │   ├── axomai_mcp.py
    │   └── mcp_config.json
    ├── rules/search-ai-standards.md           # Optional auto-applied search/AI rule
    ├── scripts/                               # 22 zero-dependency Python audit, CLI & build scripts
    │   ├── axomai_cli.py
    │   ├── fetch_and_parse.py
    │   ├── check_ai_bots.py
    │   ├── crawl_site.py
    │   ├── pagespeed_check.py
    │   ├── content_scorer.py
    │   ├── generate_llms_full.py
    │   ├── ci_gate.py
    │   ├── competitor_gap.py
    │   ├── geo_probe.py
    │   ├── render_diff.py
    │   ├── pseo_hreflang_audit.py
    │   ├── log_analyzer.py
    │   ├── topic_cluster.py
    │   ├── visual_sxo.py
    │   ├── report_history.py
    │   ├── generate_html_report.py
    │   ├── schema_validator.py
    │   ├── decay_monitor.py
    │   ├── auto_fix.py
    │   ├── index_ping.py
    │   └── notify.py
    ├── references/                            # Modular playbooks (loaded on demand)
    │   ├── 01-seo-technical-onpage.md
    │   ├── 02-aeo-answer-blocks.md
    │   ├── 03-geo-llm-citations.md
    │   ├── 04-aio-crawlers-eeat.md
    │   ├── 05-sxo-ux-conversion.md
    │   ├── gsc-ga4-telemetry.md
    │   └── frameworks/
    │       ├── nextjs-app-router.md
    │       └── astro-static.md
    ├── resources/                             # Production templates
    │   ├── llms-txt-template.md
    │   ├── jsonld-schemas.json
    │   └── audit-report-template.md
    └── examples/
        └── sample-geo-rewrite.md
```

---

## Automated Eval Suite

Verify all core audit, scoring, competitor gap, pSEO, and CI gate scripts against local fixtures:

```bash
python evals/run_evals.py
```

---

## Contributing

Contributions are welcome! To add a new framework playbook, audit check, or schema template:
1. Fork the repository and create a feature branch.
2. Keep Python scripts **standard-library only** so zero-dependency portability is preserved.
3. Validate scripts with `python -m py_compile` before opening a Pull Request.

---

## License

Released under the [MIT License](./LICENSE).
