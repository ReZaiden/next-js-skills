---
name: nextjs-ui-patterns
description: >-
  Build minimal-text list/grid cards, matching skeleton loaders, Bottom Sheet
  modals (drag handle, top-start close X, divider-less header, 240ms slide-down),
  Center Zoom dialogs, Segmented Pill tabs, floating top toasts, infinite
  scroll lists, and debounced URL-synced search. Use when implementing UI
  components, modals, filters, or interactive views.
---

# Next.js Minimal-Text UI & Modal Patterns

Deliver interfaces that feel effortless, uncluttered, and native-mobile fast. Every component enforces strict text discipline, predictable modal geometry, and clean async states.

## 1. Minimal-Text & Card Rules

- **List Item Card (`ListItemCard`)**:
  - **Visual**: One leading squircle (`w-11 h-11 rounded-xl`) holding thumbnail/icon/number.
  - **Text Budget**: Strictly **1 truncated title line** (`text-[13.5px] font-bold truncate`) + **1 compact metadata line** (`text-[11.5px] text-[var(--text-secondary)]`, short duration/counts/badge with small icons). Never put multi-line descriptions or paragraphs inside list cards.
  - **Action**: At most 1 trailing circular icon button (`w-9 h-9 rounded-full`) with `e.stopPropagation()`.
- **Grid Tiles (Quick Access / KPI / Stats)**:
  - Compact 2-column, 3-column, or 4-column grids (`rounded-2xl`, `bg-[var(--bg-card)]`, `border-[var(--border-hairline)]`).
  - Maximum 1 icon/value + 1 short label per tile.
- **Skeleton Loaders & Empty States**:
  - Every async list or widget MUST provide a matching `*Skeleton` component (`animate-pulse`, `bg-[var(--bg-card-secondary)]`) with identical outer dimensions.
  - Empty and unauthenticated states use a centered single card (`rounded-2xl py-16 px-4`) with a squircle icon, 1 short heading, 1 short sentence, and 1 primary pill/rounded CTA button.

## 2. Dual Modal System (No Side Drawers)

All modals MUST render via `createPortal(..., document.body)` after a `mounted` check, lock `document.body.style.overflow = "hidden"`, dismiss on `Escape` and backdrop click, and declare `role="dialog"` + `aria-modal="true"`.

### A. Bottom Sheet Modal (Default for Filters, Sort, Pickers, Forms)
- **Container**: `fixed inset-x-0 bottom-0 z-[80] mx-auto max-w-[440px] w-full max-h-[85vh] bg-[var(--bg-card)] border-t border-[var(--border-hairline)] rounded-t-3xl shadow-2xl overflow-hidden flex flex-col`.
- **Header Anatomy**:
  1. Top drag handle (`w-10 h-1 bg-[var(--border-hairline)] rounded-full mx-auto mt-2.5 mb-1`).
  2. Circular close `X` button (`w-7 h-7 rounded-full bg-[var(--bg-card-secondary)] border border-[var(--border-hairline)]`) pinned at `top-2.5 start-3.5`.
  3. Centered title (`text-sm font-bold text-[var(--text-primary)]`).
  4. **NO bottom divider line** (`border-b`) under the header (and omit divider above search inputs).
- **Smooth Exit Animation**: Track `isClosing` state, play `animate-slide-down-sheet` + `animate-fade-out-backdrop`, and invoke `onClose()` after `240ms`.
- **Selection Cards**: Rounded `rounded-2xl p-3 border`; selected state highlights with `border-[var(--color-primary)] bg-[var(--color-primary-container)]` and a trailing circular checkmark badge.
- **Footer**: Full-width primary action button (`w-full py-3.5 rounded-xl bg-[var(--color-primary)] text-white font-bold text-sm`).

### B. Center Zoom Dialog (Auth, PWA Install, Confirmations)
- **Container**: Centered flex overlay (`fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/65 backdrop-blur-sm`) wrapping `w-full max-w-[420px] rounded-2xl bg-[var(--bg-card)] border border-[var(--border-hairline)] p-5 shadow-2xl animate-in zoom-in-95 duration-200`.
- **Close Button**: Pinned at `top-4 end-4` (`w-7 h-7 rounded-full`).

### C. Forbidden Patterns
- **Never** build side slide-in filter drawers (`aside` sliding from left/right) or legacy multi-column `<footer>` blocks inside the mobile shell.

## 3. Navigation Pills, Toasts & Infinite Lists

- **Segmented Pill Tab Bar**: `.segmented-pill-track` (`h-[42px] rounded-[14px] p-[3.5px] border border-[var(--border-hairline)] bg-[var(--bg-card)]`) with equal-width `flex-1` buttons; active tab gets `bg-[var(--color-primary-container)] border border-[var(--color-primary-border)] text-[var(--color-primary)] font-bold`.
- **Floating Top Toast**: `.app-toast` fixed at `top: 76px`, centered pill (`rounded-full`), auto-dismissed after ~2.5-3s.
- **Infinite Scroll & URL Sync**:
  - Hydrate page 1 from Server Component `initialData` to prevent redundant client fetch on mount.
  - Observe a bottom `sentinelRef` via `IntersectionObserver` (`rootMargin: "200px"`).
  - Debounce search inputs (`250ms-350ms`), sync filters/search to URL via `window.history.replaceState` / `pushState`, and listen to `popstate` for browser Back/Forward consistency.

## Detailed Templates

- Copy-pasteable `BottomSheetModal`, `CenterDialog`, `ListItemCard` + `Skeleton`, `SegmentedTabs`, and `useInfiniteList`: [references/modal-and-card-templates.md](./references/modal-and-card-templates.md)
