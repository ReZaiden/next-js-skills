# Next.js Mobile-First UI/UX & Engineering Rules

> Scope: Apply these rules whenever designing, scaffolding, writing, refactoring, or reviewing a Next.js (App Router) + React + TypeScript + Tailwind CSS frontend project.

## 1. Layout Profiles & Mobile-First App Shell

Every project MUST choose one of two layout profiles at bootstrap, with **Mobile-First App Shell** as the default:

- **Profile A (Default) — Mobile-First Centered App Shell (`max-width: 440px`)**:
  - Wrap the app in `.mobile-app-shell` (`width: 100%; max-width: 440px; min-height: 100dvh; margin: 0 auto;`) with window-wide scroll (no inner card borders or shadows around the shell).
  - Below `640px`: `Header` and `BottomNav` are full-width edge-to-edge fixed bars (`backdrop-filter: blur(16px-20px)`, `border-hairline`) respecting `env(safe-area-inset-*)`.
  - At `>= 640px`: `Header`, `BottomNav`, and any floating mini-bar transition into centered floating capsules (`max-width: 440px`, `width: calc(100% - 28px)`, `border-radius: 999px`, `--shadow-floating`).
- **Profile B (Opt-In) — Responsive Desktop Container**:
  - Use only when the user explicitly requests a wide desktop workspace/admin layout. Keep the exact same semantic theme tokens, minimal-text cards, touch-safe hover rules, and bottom-sheet/center-dialog modal system.
- **Native App Feel & DOM Guards (Always Required)**:
  - Include `ZoomGuard` (viewport `maximumScale: 1, userScalable: false`, blocking pinch/double-tap/`Ctrl+wheel` page zoom while preserving component-level gestures where explicitly intended).
  - Include `dom-guard.ts` (safe `Node.prototype.insertBefore` / `removeChild` patch) and `translate="no"` + `class="notranslate"` + `<meta name="google" content="notranslate" />` to prevent browser translators from crashing React 19 reconciliation.
- **Touch-Safe Hover Rule (No Sticky Hover on Mobile)**:
  - Override Tailwind `hover`, `group-hover`, and `peer-hover` variants so hover styles apply ONLY under `@media (hover: hover) and (pointer: fine) and (min-width: 768px)`, and enable `future: { hoverOnlyWhenSupported: true }` (v3) or `@custom-variant hover` (v4). Never write unguarded `:hover` rules in `globals.css`.

## 2. Semantic Theme Tokens, Typography & Internationalization

- **OLED Dark Default + Clean Paper Light**:
  - Default theme is OLED Dark (`#000000` `--bg-scaffold`, `#141416` `--bg-surface`, `#1C1C1E` `--bg-card`, `#242426` `--bg-card-secondary`, `rgba(255,255,255,0.10)` `--border-hairline`).
  - Light theme is Clean Paper (`#F8F9FA` `--bg-scaffold`, `#F0F1F3` `--bg-surface`, `#FFFFFF` `--bg-card`, `#F3F4F6` `--bg-card-secondary`, `#EDE9E3` `--border-hairline`).
  - Only `--color-primary` (plus its `-light`, `-container`, `-border` tokens) and fonts change per project brand.
  - Inject the synchronous inline theme script in `<head>` before paint and synchronize `<meta name="theme-color">` (`#000000` vs `#F8F9FA`) to guarantee zero hydration flash.
- **Forbidden Legacy Tokens & Components**:
  - Strictly use the semantic tokens (`--bg-*`, `--text-*`, `--color-primary*`, `--border-hairline`, `--radius-*`). **Never** reintroduce legacy ad-hoc tokens (`--wine`, `--paper`, `--line`, `--gold`, `--cream-bg`, `--ink`, `--muted`) or hardcoded hex colors for surfaces/text in components.
  - **Never** generate side slide-in filter drawers (`*FilterDrawer`) or legacy multi-column `Footer` blocks inside the app shell; use Bottom Sheets instead.
- **Self-Hosted Fonts & Language-Agnostic RTL/LTR**:
  - Load fonts locally via `next/font/local` (zero external CDN calls). Enforce font inheritance on `input`, `textarea`, `select`, `button` and their `::placeholder`.
  - Parameterize `lang` and `dir` (`rtl` or `ltr`) from `SITE_CONFIG` in `src/lib/constants.ts`.
  - Always use CSS/Tailwind **logical properties** (`ms-*`, `me-*`, `ps-*`, `pe-*`, `start-*`, `end-*`, `text-start`, `text-end`) instead of directional `ml-`/`mr-`/`left-`/`right-`/`text-left`/`text-right` (except intentionally fixed LTR media scrubbers or directional icons).
  - Route all digit/date/duration/count formatting through `src/lib/format.ts` (supporting locale-aware numerals such as Persian digits when `locale === "fa-IR"`, or standard Latin digits when `en-US`).

## 3. Minimal-Text UI, Cards & Dual Modal System

- **Minimal-Text Discipline**:
  - Keep every screen calm, airy, and scannable with zero explanatory walls of text.
  - **List/Grid Cards**: Contain at most a squircle visual (`rounded-xl`), a 1-line truncated title (`truncate`), 1 compact metadata subtitle line (icon + short metrics), and at most 1 compact circular action button. **No multi-line paragraphs inside list cards.**
  - Provide exact-geometry `Skeleton` placeholders (`animate-pulse`) for every async list/widget and a top floating pill toast (`app-toast`) for transient feedback.
- **Dual Modal System (Portal-Rendered to `document.body`)**:
  - Every modal MUST set `role="dialog"`, `aria-modal="true"`, lock `document.body.style.overflow = "hidden"`, dismiss on `Escape` and backdrop click, and render via `createPortal` (after `mounted` check).
  - **Bottom Sheet Modal** (filters, sorting, pickers, multi-step selection, compact forms):
    - Centered `max-w-[440px]` (or `460px`), `rounded-t-3xl`, `max-h-[85vh]`, top drag handle, circular close `X` pinned to the top-start corner, centered title with **NO bottom border/divider line in the header**, `240ms` smooth exit animation (`animate-slide-down-sheet` + `animate-fade-out-backdrop`), and an optional full-width primary CTA button at the bottom.
  - **Center Zoom Dialog** (authentication, PWA install prompt, confirmations):
    - Centered `max-w-sm` / `420px`, `rounded-2xl`, `animate-in zoom-in-95` entrance.

## 4. API Client, Auth & Rendering Strategy

- **Dual-Origin API Client (`src/lib/api-client.ts`)**:
  - Resolve `INTERNAL_API_BASE_URL` on the server (Docker container -> backend) and `NEXT_PUBLIC_API_BASE_URL` in the browser, normalizing `localhost` to `127.0.0.1` for local reliability.
  - Default server `GET` fetches to `cache: "no-store"` (Pure SSR) unless explicit `next: { revalidate, tags }` is passed; support on-demand revalidation via `POST /api/revalidate` guarded by `REVALIDATION_SECRET`.
  - Normalize API errors into `ApiError(status, message, data)` matching `{"message": "...", "extra": {...}}` (`django-backend-skills` contract), and deduplicate concurrent 401 token refreshes with a single in-flight `refreshTokenPromise`.
  - Never call `fetch(...)` directly inside UI components or pages; keep all endpoints in `src/lib/*-api.ts` modules and typed DTOs in `src/types/*`.

## 5. Asset Versioning, PWA & SEO

- **Single Source of Truth Versioning**:
  - Define `ASSET_VERSION` and `SW_VERSION` once in `src/lib/constants.ts` (backed by env/build args if needed) and helper `versionedAsset(path)`. Never scatter hardcoded `?v=4` strings across files.
- **CDN-Proof PWA**:
  - Serve `/sw.js` with `Cache-Control: no-store, no-cache, must-revalidate, proxy-revalidate, max-age=0` and `Service-Worker-Allowed: /` in `next.config.ts`.
  - `ServiceWorkerRegister.tsx` registers `/sw.js?v=${SW_VERSION}` (`updateViaCache: "none"`), evicts legacy SW registrations and stale caches, reloads once on `controllerchange`, and pre-caches `/offline`.
  - Dynamic `src/app/manifest.ts` and `scripts/generate_pwa_icons.py` generate consistent icons, maskable icons, theme-recolored `<BrandLogo>` variants (`dark:hidden` / `hidden dark:block`), and `1200x630` OpenGraph image.
- **Complete SSR SEO**:
  - Include `src/app/robots.ts`, paginated `src/app/sitemap.ts`, per-route `generateMetadata` (OpenGraph, Twitter `summary_large_image`, canonical URL), and `<script type="application/ld+json">` Schema.org structured data on detail pages.

## 6. Docker, Quality Gates & Git Workflow

- **Standalone Docker**:
  - Always configure `output: "standalone"` in `next.config.ts` and ship `.dockerignore`, multi-stage `Dockerfile` (non-root `nextjs:nodejs`, `wget` healthcheck), `Dockerfile.dev`, `.env.example`, and `docker-compose.{yml,override.yml,prod.yml}` (`tmpfs: /tmp`, log rotation, named `.next/cache` volume).
- **Mandatory Quality Gates (Zero Suppressions)**:
  - Never set `eslint: { ignoreDuringBuilds: true }` or `typescript: { ignoreBuildErrors: true }` in `next.config.ts`.
  - Every change MUST pass cleanly:
    - `npm run lint`
    - `npx tsc --noEmit`
    - `npm run build`
    - `python skills/nextjs-code-review/scripts/check_design_system.py src`
- **Git Workflow**:
  - After meaningful changes in a Git repo, inspect `git status --short` and end with **one single-line Conventional Commit message** (`<type>(<scope>): <summary>`, imperative mood, <=72 chars). Never run `git commit` or `git push` automatically unless asked.

## 7. Skill Routing Guide

| Task / Area | Skill to Load |
| :--- | :--- |
| New project setup, `next.config.ts`, ESLint/TS, `layout.tsx`, `ZoomGuard`, `dom-guard`, `constants.ts` | `nextjs-project-bootstrap` |
| `globals.css` tokens, OLED Dark/Light themes, `440px` App-Shell vs Desktop profile, `Header`, `BottomNav`, touch hover | `nextjs-design-system` |
| Minimal-text cards, Skeletons, `BottomSheetModal`, `CenterDialog`, `SegmentedTabs`, `app-toast`, infinite scroll & search | `nextjs-ui-patterns` |
| Dual-URL `fetchApi`, JWT refresh, `auth-storage`, `AuthContext`/`AuthModal`, Pure SSR vs `/api/revalidate` | `nextjs-api-auth` |
| `ASSET_VERSION`, `manifest.ts`, `/sw.js`, `ServiceWorkerRegister`, `PwaInstallDialog`, `sitemap.ts`, `robots.ts`, JSON-LD, `generate_pwa_icons.py` | `nextjs-pwa-seo` |
| Multi-stage standalone `Dockerfile`, `Dockerfile.dev`, `.dockerignore`, `docker-compose*.yml` | `nextjs-docker-devops` |
| UI/UX & architecture audit, `check_design_system.py`, quality gates | `nextjs-code-review` |
