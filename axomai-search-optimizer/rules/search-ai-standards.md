---
trigger: model_decision
description: >-
  Apply when editing public web pages, metadata, sitemaps, robots.txt, llms.txt,
  or marketing/documentation content to enforce SEO, AEO, GEO, AIO, and SXO standards.
---

# Search & AI Discovery Standards

When creating or modifying public-facing pages, routes, or documentation:
1. Ensure exactly one `<h1>`, a unique 50–60 char `<title>`, and a 140–155 char meta description.
2. For question headings (`<h2>`/`<h3>` ending in `?`), provide a direct 40–60 word answer immediately below (AEO).
3. Include entity clarity, concrete numbers/tables, and connected `@graph` JSON-LD where applicable (GEO).
4. Keep core copy server-rendered (SSR/static) and never block AI search bots (`OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot`) unintentionally (AIO).
