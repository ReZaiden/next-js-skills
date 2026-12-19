# Next.js Mobile-First UI/UX & Engineering Skills

A modular, cross-agent **Rules & Skills** bundle for building and auditing production-grade **Next.js 15+ (App Router) + React 19 + TypeScript + Tailwind CSS** frontends with an opinionated, Apple-grade Mobile-First UX.

It encodes a unified design language—**440px centered mobile-first shell** (with an opt-in responsive desktop profile), **OLED Dark (`#000000`) + Clean Paper Light (`#F8F9FA`)** semantic tokens, **minimal-text cards**, **Bottom Sheet & Center Zoom modals**, **RTL/LTR logical layouts**, **centralized asset/SW versioning**, **SSR SEO**, and **standalone Docker**—paired seamlessly with [`django-backend-skill`](https://github.com/ReZaiden/django-backend-skill).

---

## Core Design & Engineering Philosophy

```text
RootLayout (localFont + zero-flash theme <head> script + dom-guard + ZoomGuard)
   │
   ▼
.mobile-app-shell (max-width: 440px; edge-to-edge <640px, floating capsules >=640px)
   │
   ├── Semantic Tokens (--bg-scaffold, --bg-card, --color-primary, --border-hairline)
   ├── Minimal-Text Cards (squircle + 1-line title + 1 compact metadata row + Skeleton)
   ├── Dual Portal Modals (Bottom Sheet w/ divider-less header | Center Zoom Dialog)
   ├── Dual-Origin API Client (INTERNAL_API_BASE_URL SSR vs NEXT_PUBLIC_API_BASE_URL CSR)
   └── Versioned PWA & SEO (ASSET_VERSION, no-store sw.js, sitemap.ts, JSON-LD)
```

### Key Guarantees
- **Consistent UI/UX Across Domains:** Swap `--color-primary`, fonts, and `SITE_CONFIG` (`lang`, `dir`, `locale`) while keeping identical layout ergonomics, spacing, radii, and modal behavior across any product.
- **No Mobile Sticky Hover or Accidental Zoom:** Tailwind `hover` variants are gated behind `@media (hover: hover) and (pointer: fine) and (min-width: 768px)`, paired with `ZoomGuard` and `dom-guard` (`notranslate`).
- **CDN-Proof Asset & PWA Versioning:** Single-source `ASSET_VERSION` / `SW_VERSION` plus `Cache-Control: no-store` on `/sw.js` and legacy worker eviction.
- **Zero-Suppression Quality Gates:** Strict `eslint`, `tsc --noEmit`, `next build`, and automated static compliance scanning.

---

## Included Skills & Rules

| Component | Purpose |
| :--- | :--- |
| [`AGENTS.md`](./AGENTS.md) / [`rules/AGENTS.md`](./rules/AGENTS.md) | Always-on design invariants, forbidden legacy patterns, and skill routing |
| [`CLAUDE.md`](./CLAUDE.md) | Pointer file (`@AGENTS.md`) for Claude Code compatibility |
| [`nextjs-project-bootstrap`](./skills/nextjs-project-bootstrap/SKILL.md) | Next.js 15+ standalone config, ESLint/TS strict, `localFont`, `dom-guard`, `ZoomGuard`, `constants.ts`, `format.ts` |
| [`nextjs-design-system`](./skills/nextjs-design-system/SKILL.md) | OLED Dark / Paper Light tokens, `440px` App-Shell vs Desktop profile, floating capsule `Header`/`BottomNav`, `<BrandLogo>` |
| [`nextjs-ui-patterns`](./skills/nextjs-ui-patterns/SKILL.md) | Minimal-text cards, Skeletons, `BottomSheetModal`, `CenterDialog`, `SegmentedTabs`, `app-toast`, infinite scroll & search |
| [`nextjs-api-auth`](./skills/nextjs-api-auth/SKILL.md) | Dual-origin `fetchApi`, `{"message","extra"}` `ApiError`, single-flight JWT refresh, `auth-storage`, `/api/revalidate` |
| [`nextjs-pwa-seo`](./skills/nextjs-pwa-seo/SKILL.md) | `ASSET_VERSION`, `manifest.ts`, `sw.js`, `ServiceWorkerRegister`, `robots.ts`, `sitemap.ts`, JSON-LD, icon generator |
| [`nextjs-docker-devops`](./skills/nextjs-docker-devops/SKILL.md) | Multi-stage standalone `Dockerfile` (non-root `nextjs`), `Dockerfile.dev`, `.dockerignore`, base/override/prod Compose |
| [`nextjs-code-review`](./skills/nextjs-code-review/SKILL.md) | UI/UX & engineering audit rubric + zero-dependency `check_design_system.py` scanner |

---

## Installation

### 1. Cross-Agent CLI (`npx skills`) — Claude Code, Cursor, Codex, Antigravity, Gemini CLI

```bash
npx skills add ReZaiden/next-js-skills
```

### 2. Google Antigravity Plugin
Install or copy this repository into `~/.gemini/config/plugins/nextjs-frontend-skill` (or via `agy plugin install`), or symlink `AGENTS.md` and `skills/` into your Next.js repo's `.agents/skills/`.

---

## Bundled CLI Utilities

### Generate PWA Icons, Dual-Theme Logos & OG Image

```bash
python skills/nextjs-pwa-seo/scripts/generate_pwa_icons.py --icon path/to/icon.png --wordmark path/to/wordmark.png --bg-color "#651326" --dark-accent "#D4627A" --light-accent "#651326" --out public
```

### Run Design System & Architecture Compliance Checks

```bash
python skills/nextjs-code-review/scripts/check_design_system.py path/to/your-frontend
```

---

## Quality Gates Expected in Target Projects

```bash
npm run lint
npx tsc --noEmit
npm run build
python skills/nextjs-code-review/scripts/check_design_system.py .
```

---

## License

[MIT](./LICENSE)
