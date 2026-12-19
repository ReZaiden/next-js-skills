---
name: nextjs-design-system
description: >-
  Implement the OLED Dark (#000000) and Clean Paper Light (#F8F9FA) semantic
  token system, Mobile-First 440px App-Shell (with optional Responsive Desktop
  Container profile), floating capsule header and bottom nav (>=640px),
  touch-safe hover rules, logical RTL/LTR styling, and CSS-only theme-aware
  BrandLogo. Use when styling pages, configuring globals.css, or building
  layout navigation shells.
---

# Next.js Design System & App Shell

Enforce a calm, Apple-grade visual identity across every project: OLED Dark by default, Clean Paper Light on toggle, hairline borders, consistent squircle radii, and a Mobile-First App Shell that elevates into floating capsules on larger viewports.

## 1. Layout Profiles

### Profile A (Default): Mobile-First Centered App Shell (`440px`)
- `.mobile-app-shell` centers all content inside `max-width: 440px` with window-level vertical scrolling (no outer card frame, border, or shadow).
- **Mobile (`< 640px`)**: `Header` (`56px + env(safe-area-inset-top)`) and `BottomNav` (`64px + env(safe-area-inset-bottom)`) are full-width edge-to-edge fixed glass bars (`backdrop-filter: blur(16px-20px)`).
- **Desktop/Tablet (`>= 640px`)**: Both `Header` (`52px`) and `BottomNav` (`60px`) detach `14px` from viewport edges, center via `left: 50%; transform: translateX(-50%)`, cap at `max-width: 440px`, and adopt `border-radius: var(--radius-pill)` + `--shadow-floating`.
- Optional floating mini-bar (e.g. audio player, active cart/checkout bar) sits strictly `10px` above `BottomNav` (`bottom: 74px` mobile, `84px` `>=640px`).

### Profile B (Opt-In): Responsive Desktop Container
- Only activate when the project is explicitly an admin console or wide desktop workspace.
- Replace `.mobile-app-shell` with `.desktop-app-shell` (`max-width: 1200px`, responsive grid breakpoints `sm:`, `md:`, `lg:`) while keeping **every semantic CSS token, card simplicity rule, bottom sheet, and touch-safe hover rule identical**.

## 2. Semantic Token Contract (Zero Legacy Tokens)

All surfaces, text, borders, and accents MUST reference semantic CSS custom properties:

| Token | Dark (Default - OLED) | Light (Clean Paper) | Usage |
| :--- | :--- | :--- | :--- |
| `--bg-scaffold` | `#000000` | `#F8F9FA` | Page background |
| `--bg-surface` | `#141416` | `#F0F1F3` | Secondary backdrop |
| `--bg-card` | `#1C1C1E` | `#FFFFFF` | Cards, sheets, dialogs |
| `--bg-card-secondary` | `#242426` | `#F3F4F6` | Nested chips, icon boxes, inputs |
| `--bg-card-pressed` | `#2C2C2E` | `#E5E7EB` | Active/pressed feedback |
| `--border-hairline` | `rgba(255,255,255,0.10)` | `#EDE9E3` | Subtle 1px card/bar borders |
| `--text-primary` | `#FFFFFF` | `#18181B` | Titles & primary copy |
| `--text-secondary` | `#8E8E93` | `#71717A` | Subtitles, metadata |
| `--text-tertiary` | `#636366` | `#A1A1AA` | Timestamps, muted hints |
| `--color-primary` | Brand dark primary | Brand light primary | Active state, CTAs |
| `--color-primary-container` | 16% alpha primary | 8% alpha primary | Active pills, icon squircles |
| `--color-primary-border` | 35% alpha primary | 22% alpha primary | Active/hover card outlines |

- **Strictly Forbidden**: Never use legacy domain-specific tokens (`--wine`, `--paper`, `--line`, `--gold`, `--cream-bg`, `--ink`, `--muted`) or raw hardcoded background/text hex colors inside components.
- **Radii Scale**: `--radius-xs: 6px`, `--radius-sm: 10px`, `--radius-default: 14px`, `--radius-md: 16px`, `--radius-lg: 20px`, `--radius-xl: 24px`, `--radius-pill: 999px`.
- **Easing**: `--ease-apple: cubic-bezier(0.16, 1, 0.3, 1)`, `--duration-quick: 180ms`, `--duration-normal: 260ms`.

## 3. Touch-Safe Hover & Tap Feedback

- Global interactive feedback: `button:active { transform: scale(0.96); opacity: 0.88; }` and `-webkit-tap-highlight-color: transparent`.
- Every `:hover` rule in CSS MUST sit inside `@media (hover: hover) and (pointer: fine) and (min-width: 768px)`.
- Add a global touch safeguard resetting `transform: none` on `:hover` under `@media (hover: none), (pointer: coarse), (max-width: 767.98px)`.

## 4. Language-Agnostic Logical Layout (RTL & LTR)

- Use Tailwind logical classes (`ms-*`, `me-*`, `ps-*`, `pe-*`, `start-*`, `end-*`, `text-start`, `text-end`) and CSS logical properties (`margin-inline-start`, `padding-inline-end`, `inset-inline-start`) for every component.
- In `Header.tsx`, keep start/end button slots at `min-w-[40px]` and center the brand wordmark or truncated page title with `absolute left-1/2 -translate-x-1/2` so side buttons never shift the center title.
- For directional back arrows, pick the icon matching `dir` (e.g., `ChevronRight` in `rtl` vs `ChevronLeft` in `ltr`, or CSS `rtl:rotate-180`).
- Use `<BrandLogo>` with CSS-only light/dark toggling (`block dark:hidden` / `hidden dark:block`) and `versionedAsset()` so logo swaps never flash on hydration.

## Detailed Reference

- Complete `globals.css` token sheet, animations, `Header.tsx`, `BottomNav.tsx`, and `BrandLogo.tsx`: [references/design-tokens-css.md](./references/design-tokens-css.md)
