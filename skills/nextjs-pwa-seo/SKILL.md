---
name: nextjs-pwa-seo
description: >-
  Configure CDN-cache-proof PWA with centralized ASSET_VERSION and SW_VERSION,
  ServiceWorkerRegister with legacy eviction and /offline precaching, dynamic
  manifest.ts, PwaInstallDialog (Chrome/Android direct prompt + iOS Safari
  step-by-step), Pillow icon/OG generator script, robots.ts, paginated
  sitemap.ts, generateMetadata, and Schema.org JSON-LD. Use when setting up
  PWA, image/asset versioning, or SEO.
---

# Next.js PWA, Asset Versioning & SEO

Ensure browsers and CDNs (such as ArvanCloud or Cloudflare) always serve fresh icons, logos, OpenGraph previews, and Service Workers while delivering complete SSR SEO and Schema.org Rich Results.

## 1. Centralized Asset & Service Worker Versioning

- Define `ASSET_VERSION`, `SW_VERSION`, and `versionedAsset(path)` **once** in `src/lib/constants.ts`.
- Reference `versionedAsset(...)` across `layout.tsx`, `manifest.ts`, `BrandLogo.tsx`, `page.tsx` metadata, and `sw.js` precache URLs—never hardcode scattered `?v=4` strings.
- Bump `ASSET_VERSION` / `SW_VERSION` whenever logos, favicons, OG cards, or Service Worker caching rules change.

## 2. CDN-Proof Service Worker & Offline Fallback

1. **HTTP Headers (`next.config.ts`)**:
   - Serve `/sw.js` with `Cache-Control: no-store, no-cache, must-revalidate, proxy-revalidate, max-age=0` and `Service-Worker-Allowed: /`.
2. **Registration & Eviction (`ServiceWorkerRegister.tsx`)**:
   - Skip registration in development unless `?pwa=1` is present.
   - Register `/sw.js?v=${SW_VERSION}` with `{ scope: "/", updateViaCache: "none" }`, then call `registration.update()`.
   - Evict legacy Service Worker registrations whose `scriptURL` lacks `v=${SW_VERSION}` and delete obsolete `caches` keys (preserving user offline media caches).
   - Reload the page once per `SW_VERSION` via `sessionStorage` on `controllerchange`, and eagerly pre-cache `/offline`.
3. **Install UX (`usePwaInstall.ts` + `PwaInstallDialog.tsx`)**:
   - Capture `beforeinstallprompt` for direct 1-tap install on Chromium/Android, detect iOS Safari to show a 3-step Add-to-Home-Screen guide inside a `CenterDialog`, and hide the install button when already running in `display-mode: standalone`.

## 3. Automated PWA Icon, Dual-Theme Logo & OG Generator

- Run `python skills/nextjs-pwa-seo/scripts/generate_pwa_icons.py` whenever branding assets change to generate:
  - `public/icons/icon-{48,72,96,128,144,152,192,384,512}x*.png` and `icon-maskable-512x512.png`
  - `public/apple-touch-icon.png` (`180x180`), `public/favicon.png` (`32x32`), `public/favicon.ico`
  - Light and dark recolored `logo*.png` / `logo-wordmark*.png`
  - `public/og-image.png` (`1200x630` social share card)

## 4. Complete SSR SEO & Rich Snippets

- **`src/app/robots.ts`**: Explicitly allow public indexable routes and disallow user-private/internal routes (`/profile`, `/api/*`, `/offline`), pointing to `${SITE_CONFIG.url}/sitemap.xml`.
- **`src/app/sitemap.ts`**: Mark `export const dynamic = "force-dynamic"`, fetch all paginated catalog endpoints via `Promise.all`, and emit canonical URLs with `priority` and `changeFrequency`.
- **Dynamic Pages (`generateMetadata` + JSON-LD)**:
  - Export `generateMetadata` returning localized `title`, `description`, `openGraph` (`locale`, `type`, `images` with `versionedAsset("/og-image.png")`), `twitter` (`summary_large_image`), and `alternates.canonical`.
  - Embed `<script type="application/ld+json">` Schema.org JSON-LD (`Product`, `Article`, `Person`, `MusicRecording`, etc.) directly in the Server Component.

## Detailed Templates

- Complete `manifest.ts`, `sw.js`, `ServiceWorkerRegister.tsx`, `usePwaInstall.ts`, `robots.ts`, `sitemap.ts`, and JSON-LD example: [references/pwa-and-seo-templates.md](./references/pwa-and-seo-templates.md)
