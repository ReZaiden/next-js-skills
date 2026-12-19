---
name: nextjs-code-review
description: >-
  Audit Next.js App Router projects and pull requests for mobile-first design
  token compliance, touch-safe hover rules, modal geometry, minimal-text UI,
  asset versioning, React 19 DOM/zoom guards, API error handling, PWA/SEO
  completeness, and Docker/lint/TS gates. Includes an automated static checker.
  Use when reviewing Next.js PRs or auditing an existing frontend.
---

# Next.js UI/UX & Engineering Audit

Run the automated static checker and tooling gates first, then review UI ergonomics, accessibility, SEO, and API/auth edge cases using the rubric below.

## Step 1: Run Automated Compliance & Quality Gates

```bash
python skills/nextjs-code-review/scripts/check_design_system.py path/to/frontend
npm run lint
npx tsc --noEmit
npm run build
```

`check_design_system.py` flags:
- Legacy ad-hoc tokens (`--wine`, `--paper`, `--line`, `--gold`, `--cream-bg`, `--ink`, `--muted`)
- Legacy `*FilterDrawer` side drawers instead of Bottom Sheets
- `eslint.ignoreDuringBuilds` or `typescript.ignoreBuildErrors` in `next.config.*`
- Direct `fetch(...)` calls inside `app/` or `components/` bypassing `src/lib/api-client.ts`
- Hardcoded `?v=...` version strings in `src/` instead of `versionedAsset()` / `SW_VERSION`
- Missing `dom-guard`, `ZoomGuard`, `notranslate`, or `ServiceWorkerRegister` in `src/app/layout.tsx`
- Unguarded `:hover` CSS rules outside `@media (hover: hover)` or missing touch-safe Tailwind `hover` config
- Directional Tailwind spacing/alignment classes (`ml-`, `mr-`, `pl-`, `pr-`, `text-left`, `text-right`) instead of logical properties (`ms-`, `me-`, `ps-`, `pe-`, `text-start`, `text-end`)
- Modal/Dialog components missing `role="dialog"` or `aria-modal="true"`

## Step 2: Semantic UI/UX & Architecture Checklist

### A. App Shell, Themes & Touch Ergonomics
- Does `.mobile-app-shell` enforce `max-width: 440px` cleanly (unless Profile B Responsive Desktop was explicitly selected)?
- Do `Header` and `BottomNav` transition smoothly from edge-to-edge mobile bars (`<640px`) to centered floating capsules (`>=640px`)?
- Does `<head>` initialize dark/light theme synchronously without hydration flash and sync `<meta name="theme-color">`?
- Are fonts self-hosted via `next/font/local` with zero external CDN requests?

### B. Minimal-Text UI & Dual Modal System
- Do list/grid cards respect the minimal-text budget (squircle visual + 1-line truncated title + 1 compact metadata row + optional circular action button)?
- Do async lists provide geometry-matched `*Skeleton` placeholders and transient feedback via floating top toast?
- Are all Bottom Sheets rendered via `createPortal` with drag handle, top-start circular `X`, **no header divider line**, `Escape` + backdrop dismissal, `body` scroll lock, and `240ms` slide-down close animation?

### C. API, Auth, PWA, SEO & Docker
- Does `api-client.ts` resolve `INTERNAL_API_BASE_URL` on server and `NEXT_PUBLIC_API_BASE_URL` in browser, deduplicate 401 token refreshes, and normalize errors to `{"message", "extra"}`?
- Does `next.config.ts` set `output: "standalone"` and `Cache-Control: no-store` on `/sw.js`?
- Do public routes export `generateMetadata` (OpenGraph, Twitter, canonical), Schema.org JSON-LD on detail pages, `robots.ts`, and paginated `sitemap.ts`?
- Are `Dockerfile` (non-root `nextjs`), `Dockerfile.dev`, `.dockerignore`, and `docker-compose*.yml` present and valid?

## Step 3: Report Format

Group findings by severity with exact `file:line` references and concrete fixes:
- **CRITICAL**: Security/auth leaks, broken SSR/Docker API resolution, or build-gate bypasses.
- **HIGH**: Legacy token drift, missing `dom-guard`/`ZoomGuard`, direct `fetch()` in UI, or missing modal accessibility/scroll-lock.
- **MEDIUM**: Hardcoded `?v=` strings, unguarded `:hover` rules, missing Skeletons, or missing SEO metadata/JSON-LD.
- **LOW**: Directional CSS classes (`ml-`/`mr-`) instead of logical properties or minor spacing polish.
