# GSC & GA4 Telemetry Playbook (High-ROI Prioritization)

When the user provides Google Search Console (GSC) or GA4 exports (CSV/JSON) or
has a GSC/GA4 MCP connected, use this workflow to prioritize optimizations.

## 1. Google Search Console (GSC) Plays
- **Striking Distance (Position 8–20, High Impressions):**
  Pages already ranking on page 2 or bottom of page 1. Apply **AEO** (40–60w answer blocks under question H2s) + **GEO** (comparison table, concrete stats, `FAQPage` schema) to push into Top 5.
- **High Impressions, Low CTR (< 2% at Position 1–5):**
  Apply **SXO + SEO** metadata rewrite: front-load the primary keyword in `<title>`, add a concrete outcome/year/number, and sharpen the meta description CTA.
- **Cannibalization Check:**
  If two URLs split impressions for the same query, consolidate into one canonical pillar page and 301-redirect or differentiate intent.

## 2. GA4 AI Referral & SXO Tracking
Track AI search referrals by filtering `sessionSource` / `pageReferrer` matching:
- `chatgpt.com` / `chat.openai.com`
- `perplexity.ai`
- `claude.ai`
- `gemini.google.com` / `copilot.microsoft.com`

Compare **Engagement Rate** and **Conversion Rate** of AI-referred sessions vs. organic Google sessions to spot **SXO** landing-page friction.
