# API Client, Auth Storage & Revalidation Templates

## 1. `src/types/api.ts`

```ts
export interface PaginatedResponse<T> {
  count: number;
  page_size: number;
  current_page: number;
  total_pages: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ApiErrorEnvelope {
  message?: string;
  extra?: Record<string, unknown>;
  detail?: string;
  non_field_errors?: string[];
}
```

## 2. `src/lib/auth-storage.ts`

```ts
const ACCESS_TOKEN_KEY = "app_access_token";
const REFRESH_TOKEN_KEY = "app_refresh_token";
const USER_KEY = "app_user";

export interface TokenPair {
  access: string;
  refresh: string;
}

export function getCookie(name: string): string | null {
  if (typeof document === "undefined") return null;
  const prefix = `${name}=`;
  for (const part of document.cookie.split(";")) {
    const trimmed = part.trimStart();
    if (trimmed.startsWith(prefix)) {
      return decodeURIComponent(trimmed.slice(prefix.length));
    }
  }
  return null;
}

export function setCookie(name: string, value: string, days = 14): void {
  if (typeof document === "undefined") return;
  const date = new Date(Date.now() + days * 86400_000);
  document.cookie = `${name}=${encodeURIComponent(value)}; expires=${date.toUTCString()}; path=/; SameSite=Lax`;
}

export function deleteCookie(name: string): void {
  if (typeof document === "undefined") return;
  document.cookie = `${name}=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT; SameSite=Lax`;
}

export function getStoredTokens(): TokenPair | null {
  if (typeof window === "undefined") return null;
  try {
    const access = localStorage.getItem(ACCESS_TOKEN_KEY) || getCookie(ACCESS_TOKEN_KEY);
    const refresh = localStorage.getItem(REFRESH_TOKEN_KEY) || getCookie(REFRESH_TOKEN_KEY);
    if (access && refresh) return { access, refresh };
  } catch {}
  return null;
}

export function getStoredAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  try {
    return localStorage.getItem(ACCESS_TOKEN_KEY) || getCookie(ACCESS_TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setStoredTokens(tokens: TokenPair): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access);
    localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh);
  } catch {}
  setCookie(ACCESS_TOKEN_KEY, tokens.access, 1);
  setCookie(REFRESH_TOKEN_KEY, tokens.refresh, 14);
}

export function clearStoredTokens(): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
  } catch {}
  deleteCookie(ACCESS_TOKEN_KEY);
  deleteCookie(REFRESH_TOKEN_KEY);
}

export function getStoredUser<T>(): T | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? (JSON.parse(raw) as T) : null;
  } catch {
    return null;
  }
}

export function setStoredUser<T>(user: T): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  } catch {}
}

export function clearStoredUser(): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.removeItem(USER_KEY);
  } catch {}
}
```

## 3. `src/lib/api-client.ts`

```ts
import { API_BASE_URL, INTERNAL_API_BASE_URL } from "./constants";
import { ApiErrorEnvelope } from "@/types/api";
import {
  getStoredAccessToken,
  getStoredTokens,
  setStoredTokens,
  clearStoredTokens,
  clearStoredUser,
} from "./auth-storage";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
    public data?: unknown
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export interface FetchOptions extends RequestInit {
  params?: Record<string, string | number | boolean | undefined>;
  skipAuth?: boolean;
  next?: { revalidate?: number | false; tags?: string[] };
}

export function normalizeBackendUrl(url?: string | null): string {
  if (!url) return "";
  return url.replace(/(https?:\/\/)?localhost(?=[:/]|$)/gi, (_, proto) =>
    proto ? `${proto}127.0.0.1` : "127.0.0.1"
  );
}

export function resolveApiUrl(endpoint: string): string {
  const isServer = typeof window === "undefined";
  const baseUrl = isServer ? INTERNAL_API_BASE_URL : API_BASE_URL;

  if (endpoint.startsWith("http://") || endpoint.startsWith("https://")) {
    if (isServer && INTERNAL_API_BASE_URL) {
      return endpoint.replace(
        /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?/i,
        INTERNAL_API_BASE_URL.replace(/\/$/, "")
      );
    }
    return normalizeBackendUrl(endpoint);
  }

  const cleanBase = baseUrl.replace(/\/$/, "");
  const cleanEndpoint = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
  return `${cleanBase}${cleanEndpoint}`;
}

export function getMediaUrl(path?: string | null): string | null {
  if (!path) return null;
  if (path.startsWith("data:") || path.startsWith("blob:")) return path;
  const normalized = normalizeBackendUrl(path);
  if (normalized.startsWith("http://") || normalized.startsWith("https://")) return normalized;
  const base = normalizeBackendUrl(API_BASE_URL).replace(/\/$/, "");
  return `${base}${normalized.startsWith("/") ? "" : "/"}${normalized}`;
}

let refreshTokenPromise: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  if (refreshTokenPromise) return refreshTokenPromise;

  refreshTokenPromise = (async () => {
    try {
      const tokens = getStoredTokens();
      if (!tokens?.refresh) {
        clearStoredTokens();
        clearStoredUser();
        return null;
      }

      const refreshUrl = `${normalizeBackendUrl(API_BASE_URL).replace(/\/$/, "")}/api/v1/auth/token/refresh/`;
      const res = await fetch(refreshUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ refresh: tokens.refresh }),
      });

      if (!res.ok) {
        clearStoredTokens();
        clearStoredUser();
        return null;
      }

      const data = (await res.json()) as { access: string; refresh?: string };
      setStoredTokens({ access: data.access, refresh: data.refresh || tokens.refresh });
      return data.access;
    } catch {
      clearStoredTokens();
      clearStoredUser();
      return null;
    } finally {
      refreshTokenPromise = null;
    }
  })();

  return refreshTokenPromise;
}

export async function fetchApi<T>(endpoint: string, options: FetchOptions = {}): Promise<T> {
  const { params, headers, skipAuth = false, next: nextOption, ...restOptions } = options;

  let url = resolveApiUrl(endpoint);
  if (params) {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null) qs.append(k, String(v));
    });
    const queryString = qs.toString();
    if (queryString) url += (url.includes("?") ? "&" : "?") + queryString;
  }

  const defaultHeaders: Record<string, string> = { Accept: "application/json" };
  if (!(restOptions.body instanceof FormData)) {
    defaultHeaders["Content-Type"] = "application/json";
  }
  if (!skipAuth) {
    const token = getStoredAccessToken();
    if (token) defaultHeaders["Authorization"] = `Bearer ${token}`;
  }

  const combinedHeaders: HeadersInit = { ...defaultHeaders, ...(headers as Record<string, string>) };
  const isServer = typeof window === "undefined";
  const requestInit: RequestInit & { next?: { revalidate?: number | false; tags?: string[] } } = {
    ...restOptions,
    headers: combinedHeaders,
  };

  if (nextOption) {
    requestInit.next = nextOption;
  } else if (isServer && (!restOptions.method || restOptions.method.toUpperCase() === "GET") && !restOptions.cache) {
    requestInit.cache = "no-store";
  }

  let response = await fetch(url, requestInit);

  const isAuthEndpoint =
    endpoint.includes("/auth/login/") ||
    endpoint.includes("/auth/token/refresh/") ||
    endpoint.includes("/auth/register/");

  if (response.status === 401 && !skipAuth && !isAuthEndpoint && !isServer) {
    const newAccess = await refreshAccessToken();
    if (newAccess) {
      response = await fetch(url, {
        ...requestInit,
        headers: { ...combinedHeaders, Authorization: `Bearer ${newAccess}` },
      });
    }
  }

  if (!response.ok) {
    let errorData: unknown = null;
    try {
      errorData = await response.json();
    } catch {}

    let message = `API request failed with status ${response.status}`;
    if (errorData && typeof errorData === "object") {
      const errObj = errorData as ApiErrorEnvelope;
      if (typeof errObj.message === "string") message = errObj.message;
      else if (typeof errObj.detail === "string") message = errObj.detail;
      else if (Array.isArray(errObj.non_field_errors) && errObj.non_field_errors.length > 0) {
        message = String(errObj.non_field_errors[0]);
      }
    }
    throw new ApiError(response.status, message, errorData);
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
```

## 4. `src/app/api/revalidate/route.ts`

```ts
import { NextRequest, NextResponse } from "next/server";
import { revalidateTag, revalidatePath } from "next/cache";

export async function POST(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  let secret = searchParams.get("secret");
  let tag = searchParams.get("tag");
  let path = searchParams.get("path");

  if (!tag && !path) {
    try {
      const raw = await request.text();
      if (raw.trim()) {
        const body = JSON.parse(raw) as Record<string, unknown>;
        if (!secret && body.secret) secret = String(body.secret);
        if (!tag && body.tag) tag = String(body.tag);
        if (!path && body.path) path = String(body.path);
      }
    } catch {}
  }

  const expected = process.env.REVALIDATION_SECRET;
  if (!expected || secret !== expected) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  if (tag) {
    revalidateTag(tag);
    return NextResponse.json({ revalidated: true, type: "tag", target: tag, timestamp: new Date().toISOString() });
  }
  if (path) {
    revalidatePath(path);
    return NextResponse.json({ revalidated: true, type: "path", target: path, timestamp: new Date().toISOString() });
  }

  return NextResponse.json({ error: "Provide ?tag=... or ?path=..." }, { status: 400 });
}

export async function GET(request: NextRequest) {
  return POST(request);
}
```
