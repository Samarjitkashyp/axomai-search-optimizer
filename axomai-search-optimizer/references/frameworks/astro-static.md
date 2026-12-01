# Astro — SEO, AEO, GEO & AIO Implementation

Use these patterns when optimizing an Astro project.

## 1. `astro.config.mjs` & Sitemap
- Set `site: "https://example.com"` in `astro.config.mjs`.
- Install/enable `@astrojs/sitemap` so `sitemap-index.xml` is generated automatically at build time.

## 2. Reusable `<BaseHead.astro>`
Pass `title`, `description`, `canonicalURL`, and `ogImage` props into a shared head component:
- `<link rel="canonical" href={new URL(Astro.url.pathname, Astro.site)} />`
- Open Graph (`og:title`, `og:description`, `og:image`, `og:url`) and Twitter Card tags.
- Render connected `@graph` JSON-LD via `<script type="application/ld+json" set:html={JSON.stringify(schema)} />`.

## 3. Static `public/robots.txt` & `public/llms.txt`
- Place `robots.txt` (with AI search bot rules + `Sitemap: https://example.com/sitemap-index.xml`) in `public/`.
- Place `llms.txt` and `llms-full.txt` in `public/` or generate them at build time from `src/content/` using `scripts/generate_llms_full.py`.

## 4. Zero-JS Content Advantage
Astro ships zero JS by default for Markdown/MDX pages, which maximizes **AIO crawler readability** and **Core Web Vitals (LCP/INP)**. Only hydrate interactive islands (`client:visible` or `client:idle`) where needed.
