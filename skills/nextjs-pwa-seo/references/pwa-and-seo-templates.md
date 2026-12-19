# PWA, Asset Versioning & SEO Templates

## 1. `src/app/manifest.ts`

```ts
import type { MetadataRoute } from "next";
import { SITE_CONFIG, versionedAsset } from "@/lib/constants";

export default function manifest(): MetadataRoute.Manifest {
  return {
    id: "/",
    name: SITE_CONFIG.title,
    short_name: SITE_CONFIG.name,
    description: SITE_CONFIG.description,
    start_url: "/",
    scope: "/",
    display: "standalone",
    orientation: "portrait",
    background_color: SITE_CONFIG.primaryBrandHex,
    theme_color: SITE_CONFIG.primaryBrandHex,
    dir: SITE_CONFIG.dir,
    lang: SITE_CONFIG.lang,
    icons: [
      { src: versionedAsset("/icons/icon-72x72.png"), sizes: "72x72", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-96x96.png"), sizes: "96x96", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-128x128.png"), sizes: "128x128", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-144x144.png"), sizes: "144x144", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-152x152.png"), sizes: "152x152", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-192x192.png"), sizes: "192x192", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-384x384.png"), sizes: "384x384", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-512x512.png"), sizes: "512x512", type: "image/png", purpose: "any" },
      { src: versionedAsset("/icons/icon-maskable-512x512.png"), sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
    screenshots: [
      {
        src: versionedAsset("/og-image.png"),
        sizes: "1200x630",
        type: "image/png",
        form_factor: "wide",
        label: SITE_CONFIG.title,
      },
    ],
  };
}
```

## 2. `public/sw.js`

```js
// Bump CACHE_NAME alongside SW_VERSION in src/lib/constants.ts
const CACHE_NAME = "app-shell-v1.0.0";
const OFFLINE_DATA_CACHE = "app-offline-data-v1";

const PRECACHE_ASSETS = [
  "/",
  "/offline",
  "/manifest.webmanifest",
  "/logo.png",
  "/logo-dark.png",
  "/favicon.ico",
];

self.addEventListener("install", (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then(async (cache) => {
      await Promise.allSettled(
        PRECACHE_ASSETS.map(async (url) => {
          try {
            const res = await fetch(url, { cache: "no-cache" });
            if (res && res.status === 200) await cache.put(url, res);
          } catch {}
        })
      );
    })
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys.map((key) => {
            if (key !== CACHE_NAME && key !== OFFLINE_DATA_CACHE) {
              return caches.delete(key);
            }
          })
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const url = new URL(request.url);

  if (request.method !== "GET" || !url.protocol.startsWith("http")) return;
  if (url.origin !== self.location.origin) return;
  if (url.pathname.includes("webpack") || url.pathname.includes("turbopack")) return;

  // Navigation: network-first, fallback to /offline or cached page
  if (request.mode === "navigate") {
    event.respondWith(
      fetch(request)
        .then((res) => {
          if (res && res.status === 200) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy).catch(() => {}));
          }
          return res;
        })
        .catch(async () => {
          const cache = await caches.open(CACHE_NAME);
          return (await cache.match("/offline")) || (await cache.match(request)) || (await cache.match("/"));
        })
    );
    return;
  }

  // Next.js RSC payloads: network-first with cache fallback
  if (url.searchParams.has("_rsc") || request.headers.get("RSC") === "1") {
    event.respondWith(
      fetch(request)
        .then((res) => {
          if (res && res.status === 200) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy).catch(() => {}));
          }
          return res;
        })
        .catch(async () => {
          const cache = await caches.open(CACHE_NAME);
          return (await cache.match(request)) || new Response("", { status: 204 });
        })
    );
    return;
  }

  // Static assets: stale-while-revalidate
  const isStatic =
    url.pathname.startsWith("/_next/static/") ||
    url.pathname.startsWith("/icons/") ||
    /\.(woff2|css|js|png|jpg|webp|svg)$/i.test(url.pathname);

  if (isStatic) {
    event.respondWith(
      caches.match(request).then((cached) => {
        const fetched = fetch(request)
          .then((res) => {
            if (res && res.status === 200) {
              const copy = res.clone();
              caches.open(CACHE_NAME).then((cache) => cache.put(request, copy).catch(() => {}));
            }
            return res;
          })
          .catch(() => cached);
        return cached || fetched;
      })
    );
  }
});
```

## 3. `src/components/pwa/ServiceWorkerRegister.tsx`

```tsx
"use client";

import { useEffect } from "react";
import { SW_VERSION } from "@/lib/constants";

const SW_SCRIPT_URL = `/sw.js?v=${SW_VERSION}`;
const CACHE_PREFIX = "app-shell-";
const CURRENT_CACHE_NAME = `${CACHE_PREFIX}${SW_VERSION}`;

export function ServiceWorkerRegister() {
  useEffect(() => {
    if (typeof window === "undefined" || !("serviceWorker" in navigator)) return;

    const isDev = process.env.NODE_ENV !== "production";
    if (isDev && !window.location.search.includes("pwa=1")) return;

    navigator.serviceWorker.addEventListener("controllerchange", () => {
      try {
        const key = `sw_reloaded_${SW_VERSION}`;
        if (!sessionStorage.getItem(key)) {
          sessionStorage.setItem(key, "true");
          window.location.reload();
        }
      } catch {}
    });

    const registerAndClean = async () => {
      try {
        if ("getRegistrations" in navigator.serviceWorker) {
          const regs = await navigator.serviceWorker.getRegistrations();
          for (const reg of regs) {
            const url = reg.active?.scriptURL || reg.installing?.scriptURL || reg.waiting?.scriptURL || "";
            if (url && !url.includes(`v=${SW_VERSION}`)) {
              await reg.unregister();
            }
          }
        }

        if ("caches" in window) {
          const keys = await window.caches.keys();
          for (const k of keys) {
            if (k.startsWith(CACHE_PREFIX) && k !== CURRENT_CACHE_NAME) {
              await window.caches.delete(k);
            }
          }
        }

        const reg = await navigator.serviceWorker.register(SW_SCRIPT_URL, {
          scope: "/",
          updateViaCache: "none",
        });
        await reg.update();

        try {
          const offlineRes = await fetch("/offline", { cache: "reload" });
          if (offlineRes.status === 200 && "caches" in window) {
            const cache = await window.caches.open(CURRENT_CACHE_NAME);
            await cache.put("/offline", offlineRes);
          }
        } catch {}
      } catch (err) {
        console.warn("[SW] Registration error:", err);
      }
    };

    if (document.readyState === "complete" || document.readyState === "interactive") {
      registerAndClean();
    } else {
      window.addEventListener("load", registerAndClean);
    }
  }, []);

  return null;
}
```

## 4. `src/app/robots.ts` & Paginated `src/app/sitemap.ts`

```ts
// src/app/robots.ts
import type { MetadataRoute } from "next";
import { SITE_CONFIG } from "@/lib/constants";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: "*",
        allow: ["/"],
        disallow: ["/profile", "/api/*", "/offline"],
      },
    ],
    sitemap: `${SITE_CONFIG.url.replace(/\/$/, "")}/sitemap.xml`,
  };
}
```

```ts
// src/app/sitemap.ts
import type { MetadataRoute } from "next";
import { SITE_CONFIG } from "@/lib/constants";

export const dynamic = "force-dynamic";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const baseUrl = SITE_CONFIG.url.replace(/\/$/, "");
  const routes: MetadataRoute.Sitemap = [
    { url: baseUrl, lastModified: new Date(), changeFrequency: "daily", priority: 1.0 },
  ];

  // Fetch all paginated dynamic items via SSR helpers and append canonical URLs
  return routes;
}
```
