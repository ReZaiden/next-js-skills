---
name: nextjs-project-bootstrap
description: >-
  Bootstrap a production-grade Next.js 15+ (App Router) + React 19 +
  TypeScript + Tailwind CSS frontend with Mobile-First 440px App-Shell (or
  optional Responsive Desktop profile), zero-flash OLED Dark/Light theme init,
  self-hosted localFont, ZoomGuard, React 19 dom-guard, strict ESLint/TS gates,
  and centralized ASSET_VERSION/SITE_CONFIG. Use when creating or initializing
  a Next.js frontend repository.
---

# Next.js Project Bootstrap

Initialize a clean, reproducible Next.js App Router foundation with native-app mobile feel, strict TypeScript/ESLint quality gates, and domain-agnostic configuration so any future product shares the exact same UX polish and engineering rigor.

## Target Repository Layout

```text
project-frontend/
├── public/
│   ├── fonts/                     # Optional fallback fonts for standalone CSS
│   ├── icons/                     # Generated PWA icon sizes (48..512 + maskable)
│   ├── apple-touch-icon.png
│   ├── favicon.ico
│   ├── favicon.png
│   ├── logo.png                   # Light-mode brand icon
│   ├── logo-dark.png              # Dark-mode brand icon
│   ├── logo-wordmark.png          # Light-mode header wordmark
│   ├── logo-wordmark-dark.png     # Dark-mode header wordmark
│   ├── og-image.png               # 1200x630 social preview card
│   └── sw.js                      # Cache-busted Service Worker
├── scripts/
│   └── generate_pwa_icons.py      # Brand logo, PWA icon, and OG image generator
├── src/
│   ├── app/
│   │   ├── api/revalidate/route.ts
│   │   ├── offline/page.tsx
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   ├── manifest.ts
│   │   ├── not-found.tsx
│   │   ├── page.tsx
│   │   ├── robots.ts
│   │   └── sitemap.ts
│   ├── components/
│   │   ├── auth/                  # AuthModal + forms (when auth enabled)
│   │   ├── common/                # BrandLogo, SortFilterModal, Toast
│   │   ├── features/<domain>/     # Feature views & domain components
│   │   ├── layout/                # Header, BottomNav, AppShell, ZoomGuard
│   │   └── pwa/                   # ServiceWorkerRegister, PwaInstallButton/Dialog
│   ├── context/                   # AuthContext, Toast/UI providers
│   ├── fonts/                     # Self-hosted .woff2 files loaded via next/font/local
│   ├── hooks/                     # useInfiniteList, usePwaInstall, useDebouncedValue
│   ├── lib/
│   │   ├── api-client.ts          # Dual-origin SSR/CSR fetch + JWT refresh
│   │   ├── auth-storage.ts        # Cookie + localStorage token persistence
│   │   ├── constants.ts           # SITE_CONFIG, ASSET_VERSION, SW_VERSION, API URLs
│   │   ├── dom-guard.ts           # React 19 translator-safe DOM patch
│   │   ├── format.ts              # Locale-aware digits, counts, dates, durations
│   │   └── utils.ts               # cn() and small pure helpers
│   └── types/
│       └── api.ts                 # PaginatedResponse<T>, ApiError envelope, DTOs
├── .dockerignore
├── .env.example
├── docker-compose.yml
├── docker-compose.override.yml
├── docker-compose.prod.yml
├── Dockerfile
├── Dockerfile.dev
├── eslint.config.mjs
├── next.config.ts
├── postcss.config.mjs
├── tailwind.config.ts             # Or CSS @theme / @custom-variant in Tailwind v4
└── tsconfig.json
```

## Bootstrap Decision Matrix (Confirm Before Generating)

Keep the core baseline (`next.config.ts` with `output: "standalone"`, `eslint.config.mjs`, `tsconfig.json`, semantic OLED Dark/Paper Light tokens, `dom-guard.ts`, `ZoomGuard.tsx`, centralized `ASSET_VERSION`, `nextjs-docker-devops`, `nextjs-pwa-seo`) enabled on every project, and pick the profile across these axes:

| Axis | Default | Alternatives |
| :--- | :--- | :--- |
| **Layout Profile** | `mobile-shell` (`max-width: 440px` + capsule bars `>=640px`) | `responsive-desktop` (wide admin/workspace container) |
| **Direction & Locale** | `rtl` / `fa-IR` (with logical CSS + `toLocalizedDigits`) | `ltr` / `en-US` (or configurable multi-locale) |
| **Auth (`src/lib/auth-storage.ts`)** | JWT Access/Refresh (`AuthContext` + `AuthModal`) | Session cookie / None |
| **Backend Integration** | Django DRF (`django-backend-skills` `{"message","extra"}` envelope) | Custom REST API |

## Bootstrap Workflow

1. **Configure Strict Tooling (`next.config.ts`, `eslint.config.mjs`, `tsconfig.json`)**:
   - Set `output: "standalone"` in `next.config.ts`, add `Cache-Control: no-store` + `Service-Worker-Allowed: /` headers for `/sw.js`, and configure `images.remotePatterns`.
   - **Never** set `eslint: { ignoreDuringBuilds: true }` or `typescript: { ignoreBuildErrors: true }`.
   - Configure `eslint.config.mjs` with `next/core-web-vitals` and `next/typescript`.
   - See [references/core-setup-templates.md](./references/core-setup-templates.md).

2. **Define Single Source of Truth (`src/lib/constants.ts`, `src/lib/format.ts`)**:
   - Centralize `ASSET_VERSION`, `SW_VERSION`, `versionedAsset(path)`, `API_BASE_URL`, `INTERNAL_API_BASE_URL`, and `SITE_CONFIG` (`name`, `title`, `description`, `url`, `locale`, `dir`, `themeStorageKey`).
   - Implement locale-aware `formatDigits()`, `formatCompactCount()`, `formatDuration()`, and `formatLocalizedDate()` in `src/lib/format.ts` so both RTL (`fa-IR`) and LTR (`en-US`, etc.) projects work without rewriting UI components.

3. **Wire Root Layout & Native App Guards (`src/app/layout.tsx`, `dom-guard.ts`, `ZoomGuard.tsx`)**:
   - Load self-hosted `.woff2` fonts via `next/font/local` (zero external CDN requests).
   - Import `@/lib/dom-guard` first in `layout.tsx` and set `translate="no"`, `className="notranslate"`, and `<meta name="google" content="notranslate" />` to prevent browser translation extensions from mutating React 19 text nodes.
   - Inject the synchronous `<head>` theme-initialization script reading `SITE_CONFIG.themeStorageKey` and updating `<meta name="theme-color">` (`#000000` dark / `#F8F9FA` light) before first paint.
   - Render `<ZoomGuard />` and wrap `<Header />`, `<main className="screen-scroll-body flex-1">`, and `<BottomNav />` inside `.mobile-app-shell` (or `.desktop-app-shell` if Profile B).

4. **Add Design System, PWA/SEO & Docker**:
   - Load `nextjs-design-system` for `globals.css` tokens, `Header`, `BottomNav`, and `<BrandLogo>`.
   - Load `nextjs-pwa-seo` for `manifest.ts`, `sw.js`, `ServiceWorkerRegister`, `robots.ts`, `sitemap.ts`, and `scripts/generate_pwa_icons.py`.
   - Load `nextjs-docker-devops` for `Dockerfile`, `Dockerfile.dev`, `.dockerignore`, and `docker-compose*.yml`.

## Verification

```bash
npm run lint
npx tsc --noEmit
npm run build
```
