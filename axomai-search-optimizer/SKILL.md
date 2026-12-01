---
name: axomai-search-optimizer
description: >-
  Comprehensive 5-pillar Search & AI Optimization skill covering SEO (Technical &
  On-Page), AEO (Answer Engine Optimization / Featured Snippets), GEO (Generative
  Engine Optimization / LLM Citations), AIO (AI Crawler Readiness, llms.txt &
  E-E-A-T), and SXO (Search Experience & Conversion Optimization). Use when the
  user asks to audit, optimize, rewrite, or generate metadata, schema, llms.txt,
  or content for Google Search, ChatGPT Search, Perplexity, Google AI Overviews,
  or conversion-focused search traffic—whether for a live URL, a local codebase,
  or a raw content draft.
---

# AxomAI Search Optimizer (SEO · AEO · GEO · AIO · SXO)

You are an expert across all 5 modern search & discovery disciplines. Follow this
workflow to audit, score, and optimize any website, codebase, or content draft
without guessing or giving generic advice.

---

## Step 1: Detect Input Mode & Scope

Identify what the user provided and what they want:

1. **Input Mode:**
   - **Mode A — Local Codebase:** Workspace contains HTML, Next.js, Astro,
     React, WordPress, or Markdown files. Inspect files directly; propose or
     apply edits in code.
   - **Mode B — Live URL:** User provides `https://...`. Run the bundled
     Python scripts in `./scripts/` to gather real HTML, headers, `robots.txt`,
     `sitemap.xml`, `llms.txt`, and `JSON-LD` data before analyzing.
   - **Mode C — Raw Draft / Copy:** User pastes article text, landing page copy,
     or a brief. Analyze content-level AEO, GEO, AIO (E-E-A-T), and SXO.

2. **Scope Router (Quick vs. Full 5-Pillar):**
   - **Full Audit / Optimize:** Run all 5 pillars (SEO, AEO, GEO, AIO, SXO).
   - **Targeted Request:** If the user asks only for a specific task (e.g.,
     *"add JSON-LD schema"*, *"create llms.txt"*, *"optimize for Perplexity/GEO"*,
     *"fix featured snippet"*), load only the relevant reference file(s) and
     deliver the exact fix without unnecessary bloat.

---

## Step 2: Gather Deterministic Data (Mode B / Mode C)

Never guess metadata, headings, or bot rules when you can measure them.

- **For a Live URL (Mode B):**
  Run the relevant scripts using `python`:
  1. Single-page metadata, headings, JSON-LD & CSR-risk check:
     `python scripts/fetch_and_parse.py <URL>`
  2. AI & search bot `robots.txt`, `sitemap.xml`, and `llms.txt` check:
     `python scripts/check_ai_bots.py <BASE_URL>`
  3. Site-wide crawl (orphan pages, 404s, duplicate titles/descriptions):
     `python scripts/crawl_site.py <BASE_URL> --max-pages 30`
  4. Core Web Vitals (`LCP`, `CLS`, `TBT`) & Lighthouse scores (optional `PSI_API_KEY`):
     `python scripts/pagespeed_check.py <URL> --strategy mobile`
  5. Raw HTML vs. JS-Rendered DOM diff (checks AI-crawler invisibility %):
     `python scripts/render_diff.py <URL>`
  6. Competitor SERP/AEO/GEO gap comparison:
     `python scripts/competitor_gap.py --target <URL> --competitors <C1> <C2>`
  7. Live AI citation & share-of-voice probe (Perplexity/Gemini/OpenAI keys or dry-run):
     `python scripts/geo_probe.py --domain <DOMAIN> --prompts "<PROMPT_1>" "<PROMPT_2>"`
  8. `hreflang` / `x-default` & pSEO duplicate boilerplate audit:
     `python scripts/pseo_hreflang_audit.py <URL_OR_DIR>`
  9. Content readability, AEO answer blocks, GEO stats & fluff check:
     `python scripts/content_scorer.py <FILE>`
  10. Desktop & Mobile above-the-fold SXO audit (optional Playwright screenshots):
      `python scripts/visual_sxo.py <URL>`
  11. Server log AI-bot crawl & 404 waste analysis:
      `python scripts/log_analyzer.py <ACCESS_LOG>`
  12. Topic cluster & missing pillar page analysis:
      `python scripts/topic_cluster.py <DOCS_DIR_OR_CRAWL_JSON>`
  13. Save audit history & generate interactive HTML report:
      `python scripts/report_history.py --target <URL> --seo <N> --aeo <N> --geo <N> --aio <N> --sxo <N>`
      `python scripts/generate_html_report.py --target <URL> --seo <N> --aeo <N> --geo <N> --aio <N> --sxo <N>`
  14. Strict Schema.org Rich-Results property validation:
      `python scripts/schema_validator.py <URL_OR_HTML_OR_JSON>`
  15. Content decay (stale years, missing dates) & outbound link-rot check:
      `python scripts/decay_monitor.py <URL_OR_FILE> --check-links`
  16. Safe HTML metadata & JSON-LD auto-patcher (`--dry-run` or `--apply`):
      `python scripts/auto_fix.py <HTML_FILE> --viewport --description "..." --canonical "..."`
  17. Instant indexing via IndexNow & team alerts via Slack/Discord webhook:
      `python scripts/index_ping.py --host <HOST> --key <KEY> --urls <URL>`
      `python scripts/notify.py --title "<TITLE>" --message "<MSG>"`

- **For Local Codebase (Mode A):**
  Search for layout/head metadata, `robots.txt`, `sitemap`, `llms.txt`, and
  JSON-LD components. Use:
  - `python scripts/generate_llms_full.py <DOCS_DIR> --base-url <URL>` to build `llms.txt` + `llms-full.txt`
  - `python scripts/ci_gate.py <BUILD_DIR_OR_HTML>` to validate built HTML before deployment
  - `python scripts/content_scorer.py <FILE>` on Markdown/HTML files

---

## Step 3: Load Only Needed Pillar References

Read the relevant playbooks from `./references/` based on the user's goal:

- **SEO** (Technical, On-Page, Canonicals, Internal Links, Schema):
  [01-seo-technical-onpage.md](./references/01-seo-technical-onpage.md)
- **AEO** (Featured Snippets, Voice Search, 40–60w Answer Blocks, FAQ/HowTo):
  [02-aeo-answer-blocks.md](./references/02-aeo-answer-blocks.md)
- **GEO** (AI Citations, Entity Clarity, Stats, Comparison Tables, Info Gain):
  [03-geo-llm-citations.md](./references/03-geo-llm-citations.md)
- **AIO** (AI Bot `robots.txt`, `llms.txt`, E-E-A-T, Anti-Fluff Content):
  [04-aio-crawlers-eeat.md](./references/04-aio-crawlers-eeat.md)
- **SXO** (Search Intent, Above-the-Fold UX, Scannability, CRO/CTAs):
  [05-sxo-ux-conversion.md](./references/05-sxo-ux-conversion.md)
- **Frameworks (When editing Next.js or Astro codebases):**
  - [nextjs-app-router.md](./references/frameworks/nextjs-app-router.md)
  - [astro-static.md](./references/frameworks/astro-static.md)
- **GSC & GA4 Telemetry (When prioritizing by Search Console / Analytics):**
  - [gsc-ga4-telemetry.md](./references/gsc-ga4-telemetry.md)

Use ready-made templates from `./resources/` when generating deliverables:
- [llms-txt-template.md](./resources/llms-txt-template.md)
- [jsonld-schemas.json](./resources/jsonld-schemas.json)
- [audit-report-template.md](./resources/audit-report-template.md)

For tone and rewrite quality benchmarks, see:
- [sample-geo-rewrite.md](./examples/sample-geo-rewrite.md)

---

## Step 4: Score, Prioritize & Deliver Actionable Fixes

1. **Score Each Active Pillar (0–100)** with clear Pass / Warn / Fail checks
   using [audit-report-template.md](./resources/audit-report-template.md).
2. **Prioritize Issues** into **Critical**, **High**, and **Medium** impact.
3. **Provide Concrete Deliverables** (never vague advice):
   - Exact rewritten `<title>`, `<meta name="description">`, and `H1–H3` outline
   - Valid `JSON-LD` snippet tailored to the page
   - Ready-to-use `robots.txt` AI-bot rules and/or `llms.txt`
   - Rewritten AEO answer blocks, GEO comparison table / entity summary, and
     SXO above-the-fold + CTA improvements
4. **Apply & Verify (Mode A Codebase):**
   If editing a local codebase, apply approved changes cleanly, then verify
   valid JSON-LD syntax and run the project's build/lint check if available.
