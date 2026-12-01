# Pillar 1: SEO (Technical & On-Page)

Use this checklist when auditing or optimizing a page or codebase for classic
search engines (Google, Bing).

## 1. Technical Crawlability & Indexing
- **HTTP Status:** Target URL returns `200 OK` without unnecessary redirect chains (>1 hop).
- **Canonical Tag:** `<link rel="canonical" href="...">` is present, absolute, and self-referencing (unless intentionally consolidating duplicates).
- **Robots Meta:** No accidental `noindex` or `nofollow` on indexable pages.
- **Sitemap:** Page is included in `sitemap.xml` with valid `<loc>` and `<lastmod>`.
- **HTTPS & Security:** Served over HTTPS; no mixed content warnings.
- **Mobile Viewport:** `<meta name="viewport" content="width=device-width, initial-scale=1">` is present.

## 2. On-Page Metadata & Structure
- **Title Tag:** 50–60 characters, primary keyword near the start, compelling click hook, unique per page.
- **Meta Description:** 140–155 characters, summarizes value + subtle CTA, includes primary/secondary keyword naturally.
- **Heading Hierarchy:**
  - Exactly **one `<h1>`** matching the core search intent.
  - Logical `<h2>` → `<h3>` nesting (no skipped levels like `H1` → `H4`).
- **URL Slug:** Short, lowercase, hyphen-separated, descriptive (avoid IDs or dates unless news).
- **Open Graph & Twitter Cards:** `og:title`, `og:description`, `og:image`, `og:type`, `twitter:card` present for clean social sharing.

## 3. Links, Media & Structured Data
- **Images:** Descriptive `alt` attributes on informative images; modern formats (WebP/AVIF); explicit `width`/`height` or aspect ratio to prevent CLS.
- **Internal Linking:** Contextual links to pillar/related pages using descriptive anchor text (never *"click here"*).
- **JSON-LD Schema:** Valid structured data matching visible page content (`Organization`, `WebSite`, `Article`, `Product`, `SoftwareApplication`, `BreadcrumbList`).
