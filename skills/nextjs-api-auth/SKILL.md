---
name: nextjs-api-auth
description: >-
  Implement dual-origin SSR/CSR fetchApi (INTERNAL_API_BASE_URL vs
  NEXT_PUBLIC_API_BASE_URL), localhost->127.0.0.1 normalization, standardized
  {"message", "extra"} ApiError parsing, single-flight JWT token refresh,
  dual cookie+localStorage auth storage, Pure SSR cache:no-store, and
  secret-guarded /api/revalidate. Use when building API clients, auth flows, or
  SSR data loading.
---

# Next.js API Client, Auth & SSR Data Strategy

Connect Next.js Server Components and Browser Client Components reliably to backend REST APIs (such as `django-backend-skills` backends) across both local development and Docker networks.

## 1. Dual-Origin Resolution & URL Normalization

- **Server (`typeof window === "undefined"`)**: Resolve relative endpoints against `INTERNAL_API_BASE_URL` (e.g. `http://host.docker.internal:8000` or `http://web:8000` inside Docker), and rewrite any `http://localhost:8000` / `http://127.0.0.1:8000` absolute backend media/API URLs to `INTERNAL_API_BASE_URL` during SSR.
- **Browser**: Resolve against `NEXT_PUBLIC_API_BASE_URL` and normalize `localhost` -> `127.0.0.1` via `normalizeBackendUrl()` to avoid IPv6/hosts resolution stalls on Windows/macOS.
- **Centralization**: Never invoke `fetch(...)` directly inside React components or route `page.tsx` files. Route all calls through `fetchApi<T>()` in `src/lib/api-client.ts` and domain-scoped wrappers (`src/lib/*-api.ts`).

## 2. Error Contract (`ApiError`) & Single-Flight JWT Refresh

- Parse failed HTTP responses into `ApiError(status, message, data)` prioritizing:
  1. `data.message` (matching `django-backend-skills` `{"message": "...", "extra": {...}}` envelope)
  2. `data.detail`
  3. `data.non_field_errors[0]`
- **401 Token Refresh**:
  - Maintain a module-level `refreshTokenPromise: Promise<string | null> | null` so simultaneous 401 responses trigger **only one** `/auth/token/refresh/` POST and share the new access token.
  - Skip refresh on login/register/refresh endpoints and on SSR (`isServer === true`).
  - On refresh failure, clear stored tokens and user cache cleanly.
- **FormData Safety**: Omit `"Content-Type": "application/json"` when `options.body instanceof FormData` so the browser sets the multipart boundary automatically.

## 3. Auth Storage (`src/lib/auth-storage.ts`)

- Store `access` and `refresh` tokens in both `localStorage` and `SameSite=Lax` cookies (`access` 1 day, `refresh` 14 days) so tokens survive private-mode `localStorage` restrictions while staying readable across tabs.
- Persist non-sensitive user profile snapshots (`getStoredUser` / `setStoredUser`) for instant UI hydration, refreshed in the background via `/auth/me/` on mount.

## 4. Pure SSR vs ISR + On-Demand Revalidation

- Default server `GET` calls in `fetchApi` to `cache: "no-store"` when neither `next` nor `cache` is passed, preventing stale dynamic data behind proxies/CDNs.
- For cacheable public pages, pass `next: { revalidate, tags }` and expose `src/app/api/revalidate/route.ts` accepting `REVALIDATION_SECRET` + `?tag=...` or `?path=...` (query or JSON body).

## Detailed Reference

- Complete `api-client.ts`, `auth-storage.ts`, `types/api.ts`, and `api/revalidate/route.ts`: [references/api-client-and-auth.md](./references/api-client-and-auth.md)
