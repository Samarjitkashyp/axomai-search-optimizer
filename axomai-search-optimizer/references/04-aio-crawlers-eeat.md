# Pillar 4: AIO (AI Optimization — Crawler Readiness & E-E-A-T)

AIO covers two critical layers: making your site **machine-readable for AI agents**
and ensuring your content passes **human + algorithmic E-E-A-T** quality bars.

## 1. AI Crawler & Agent Readiness (Technical AIO)
- **`robots.txt` Policy:** Explicitly decide whether to allow search/retrieval AI bots:
  - Search/Citation Bots (usually **Allow** for visibility): `OAI-SearchBot`, `PerplexityBot`, `ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `Applebot`.
  - Training Bots (allow or disallow per business policy): `GPTBot`, `ClaudeBot`, `Google-Extended`, `CCBot`, `Bytespider`.
  - Ensure `robots.txt` does **not** accidentally block CSS/JS needed for rendering or return 403/5xx to legitimate bots.
- **`llms.txt` Standard (`/llms.txt`):**
  Provide a clean Markdown index at the site root summarizing the brand, core docs/pages, and canonical links so AI agents can navigate the site without scraping noisy navigation HTML.
- **Clean Semantic HTML / SSR:**
  Core copy and JSON-LD should be present in initial server-rendered HTML (avoid hiding primary content behind client-only JS waterfalls or login walls if public discovery is desired).

## 2. E-E-A-T & Anti-Slop Content Quality (Content AIO)
- **Experience & Authorship:** Visible author name, role/credentials, and link to author bio or `Person` schema.
- **Freshness:** Clear `datePublished` and `dateModified` (both visible and in JSON-LD).
- **Source Grounding:** Outbound links to primary documentation, standards, or credible studies when citing external facts.
- **Zero AI Fluff:** Remove repetitive transitions, padded intros, and vague filler; every paragraph must add new information.
