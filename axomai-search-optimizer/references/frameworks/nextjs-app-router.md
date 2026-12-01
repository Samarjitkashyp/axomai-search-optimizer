# Next.js (App Router) — SEO, AEO, GEO & AIO Implementation

Use these idiomatic App Router patterns when editing a Next.js codebase.

## 1. Metadata & Canonicals (`app/layout.tsx` & `page.tsx`)
- Always define `metadataBase` in root `app/layout.tsx` so relative OG images and canonicals resolve to absolute URLs:
  ```ts
  export const metadata: Metadata = {
    metadataBase: new URL("https://example.com"),
    alternates: { canonical: "./" },
  };
  ```
- For dynamic routes, use `generateMetadata()` and set page-specific `title`, `description`, `openGraph`, and `alternates.canonical`.

## 2. Dynamic `robots.ts` & `sitemap.ts`
- **`app/robots.ts`**: Explicitly allow search & AI retrieval bots (`Googlebot`, `Bingbot`, `OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot`) while disallowing `/api/` and `/admin/`.
- **`app/sitemap.ts`**: Export all canonical public routes with `lastModified`.

## 3. `/llms.txt` Route (`app/llms.txt/route.ts`)
Serve `llms.txt` as `text/plain; charset=utf-8` from an App Router route handler or place static `public/llms.txt` and `public/llms-full.txt`.

## 4. Connected `@graph` JSON-LD in Server Components
Render JSON-LD directly in a Server Component (so it appears in initial SSR HTML for AI crawlers, not only after client hydration):
```tsx
<script
  type="application/ld+json"
  dangerouslySetInnerHTML={{ __html: JSON.stringify(graphSchema) }}
/>
```
Avoid `"use client"` on content-heavy marketing/blog pages so AI bots receive full SSR HTML.
