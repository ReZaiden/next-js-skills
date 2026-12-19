# Core Bootstrap Templates

Ready-to-adapt templates for initializing a Next.js 15+ frontend following the mobile-first engineering standard.

## 1. `next.config.ts`

```ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  async headers() {
    return [
      {
        source: "/sw.js",
        headers: [
          {
            key: "Cache-Control",
            value: "no-store, no-cache, must-revalidate, proxy-revalidate, max-age=0",
          },
          {
            key: "Service-Worker-Allowed",
            value: "/",
          },
        ],
      },
    ];
  },
  images: {
    remotePatterns: [
      { protocol: "http", hostname: "localhost", port: "8000", pathname: "/**" },
      { protocol: "http", hostname: "127.0.0.1", port: "8000", pathname: "/**" },
      // Add production CDN/media hostnames via env or explicit entries
    ],
  },
};

export default nextConfig;
```

## 2. `eslint.config.mjs` (Flat Config for Next.js 15+ / ESLint 9)

```js
import { dirname } from "path";
import { fileURLToPath } from "url";
import { FlatCompat } from "@eslint/eslintrc";

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const compat = new FlatCompat({
  baseDirectory: __dirname,
});

const eslintConfig = [
  ...compat.extends("next/core-web-vitals", "next/typescript"),
  {
    rules: {
      "@next/next/no-img-element": "off", // Dynamic backend URLs & CSS dark/light dual-img swaps
    },
  },
];

export default eslintConfig;
```

## 3. `tailwind.config.ts` (Touch-Safe Hover Variant)

```ts
import type { Config } from "tailwindcss";
import plugin from "tailwindcss/plugin.js";

const config: Config = {
  darkMode: ["class"],
  future: {
    hoverOnlyWhenSupported: true,
  },
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
        popover: {
          DEFAULT: "hsl(var(--popover))",
          foreground: "hsl(var(--popover-foreground))",
        },
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
        },
        secondary: {
          DEFAULT: "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },
        muted: {
          DEFAULT: "hsl(var(--muted-hsl))",
          foreground: "hsl(var(--muted-foreground))",
        },
        accent: {
          DEFAULT: "hsl(var(--accent))",
          foreground: "hsl(var(--accent-foreground))",
        },
        destructive: {
          DEFAULT: "hsl(var(--destructive))",
          foreground: "hsl(var(--destructive-foreground))",
        },
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
      fontFamily: {
        sans: ["var(--font-sans-local)", "var(--font-ui)", "-apple-system", "sans-serif"],
        display: ["var(--font-display-local)", "var(--font-sans-local)", "serif"],
      },
    },
  },
  plugins: [
    plugin(function ({ addVariant }) {
      addVariant(
        "hover",
        "@media (hover: hover) and (pointer: fine) and (min-width: 768px) { &:hover }"
      );
      addVariant(
        "group-hover",
        "@media (hover: hover) and (pointer: fine) and (min-width: 768px) { :merge(.group):hover & }"
      );
      addVariant(
        "peer-hover",
        "@media (hover: hover) and (pointer: fine) and (min-width: 768px) { :merge(.peer):hover ~ & }"
      );
    }),
  ],
};

export default config;
```

> If using Tailwind CSS v4 (`@import "tailwindcss";`), register the equivalent touch-safe hover override in `globals.css`:
> ```css
> @custom-variant hover (&:where(@media (hover: hover) and (pointer: fine) and (min-width: 768px)):hover);
> ```

## 4. `src/lib/constants.ts` (Single Source of Truth)

```ts
export const ASSET_VERSION = process.env.NEXT_PUBLIC_ASSET_VERSION || "1";
export const SW_VERSION = process.env.NEXT_PUBLIC_SW_VERSION || `v${ASSET_VERSION}.0.0`;

export function versionedAsset(path: string): string {
  if (!path) return path;
  const separator = path.includes("?") ? "&" : "?";
  return `${path}${separator}v=${ASSET_VERSION}`;
}

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export const INTERNAL_API_BASE_URL =
  process.env.INTERNAL_API_BASE_URL ||
  process.env.NEXT_PUBLIC_API_BASE_URL ||
  "http://127.0.0.1:8000";

export const SITE_CONFIG = {
  name: "App Name",
  title: "App Name | Short Tagline",
  description: "Concise product summary for OpenGraph and search engines.",
  url: process.env.NEXT_PUBLIC_SITE_URL || "http://127.0.0.1:3000",
  lang: "fa",          // e.g. "fa" or "en"
  locale: "fa_IR",     // e.g. "fa_IR" or "en_US"
  dir: "rtl" as const, // "rtl" | "ltr"
  themeStorageKey: "app_theme",
  primaryBrandHex: "#651326",
};
```

## 5. `src/lib/dom-guard.ts` (React 19 Browser-Translator Guard)

```ts
"use client";

/**
 * Safe DOM Patch Guard for React 19 / Next.js
 * Prevents "NotFoundError: Node.insertBefore / removeChild" caused by browser
 * translation extensions mutating text nodes into <font> or <span> wrappers.
 */
if (typeof window !== "undefined") {
  const originalInsertBefore = Node.prototype.insertBefore;
  Node.prototype.insertBefore = function <T extends Node>(
    newNode: T,
    referenceNode: Node | null
  ): T {
    if (!newNode) return newNode;
    try {
      if (referenceNode && referenceNode.parentNode !== this) {
        return originalInsertBefore.call(this, newNode, null) as T;
      }
      return originalInsertBefore.call(this, newNode, referenceNode) as T;
    } catch {
      try {
        return originalInsertBefore.call(this, newNode, null) as T;
      } catch {
        return newNode;
      }
    }
  };

  const originalRemoveChild = Node.prototype.removeChild;
  Node.prototype.removeChild = function <T extends Node>(child: T): T {
    if (!child) return child;
    try {
      if (child.parentNode !== this) {
        return child;
      }
      return originalRemoveChild.call(this, child) as T;
    } catch {
      return child;
    }
  };
}

export {};
```

## 6. `src/components/layout/ZoomGuard.tsx`

```tsx
"use client";

import "@/lib/dom-guard";
import { useEffect } from "react";

/**
 * Prevents whole-page manual zooming across mobile and desktop (pinch-to-zoom,
 * double-tap zoom, Ctrl/Cmd + wheel, Ctrl/Cmd + +/-/0) for native-app feel.
 */
export function ZoomGuard() {
  useEffect(() => {
    if (typeof window === "undefined") return;

    const handleGesture = (e: Event) => e.preventDefault();

    const handleTouchMove = (e: TouchEvent) => {
      if (e.touches.length > 1) e.preventDefault();
    };

    let lastTouchEnd = 0;
    const handleTouchEnd = (e: TouchEvent) => {
      const now = Date.now();
      if (now - lastTouchEnd <= 300) {
        const target = e.target as HTMLElement | null;
        const isInteractive =
          target &&
          (target.tagName === "INPUT" ||
            target.tagName === "TEXTAREA" ||
            target.tagName === "BUTTON" ||
            target.tagName === "SELECT");
        if (!isInteractive) {
          e.preventDefault();
        }
      }
      lastTouchEnd = now;
    };

    const handleWheel = (e: WheelEvent) => {
      if (e.ctrlKey || e.metaKey) e.preventDefault();
    };

    const handleKeyDown = (e: KeyboardEvent) => {
      if (
        (e.ctrlKey || e.metaKey) &&
        ["+", "-", "=", "0", "NumpadAdd", "NumpadSubtract"].includes(e.key)
      ) {
        e.preventDefault();
      }
    };

    window.addEventListener("gesturestart", handleGesture, { passive: false });
    window.addEventListener("gesturechange", handleGesture, { passive: false });
    window.addEventListener("gestureend", handleGesture, { passive: false });
    window.addEventListener("touchmove", handleTouchMove, { passive: false });
    window.addEventListener("touchend", handleTouchEnd, { passive: false });
    window.addEventListener("wheel", handleWheel, { passive: false });
    window.addEventListener("keydown", handleKeyDown);

    return () => {
      window.removeEventListener("gesturestart", handleGesture);
      window.removeEventListener("gesturechange", handleGesture);
      window.removeEventListener("gestureend", handleGesture);
      window.removeEventListener("touchmove", handleTouchMove);
      window.removeEventListener("touchend", handleTouchEnd);
      window.removeEventListener("wheel", handleWheel);
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, []);

  return null;
}
```

## 7. `src/lib/format.ts` (Locale-Agnostic Formatting)

```ts
import { SITE_CONFIG } from "./constants";

const PERSIAN_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];

export function formatDigits(
  value: string | number | null | undefined,
  lang: string = SITE_CONFIG.lang
): string {
  if (value === null || value === undefined) return "";
  const str = String(value);
  if (lang === "fa") {
    return str.replace(/\d/g, (d) => PERSIAN_DIGITS[parseInt(d, 10)]);
  }
  return str;
}

export function toAsciiDigits(value: string | number | null | undefined): string {
  if (value === null || value === undefined) return "";
  const map: Record<string, string> = {
    "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4",
    "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
    "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
    "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
  };
  return String(value)
    .replace(/[۰-۹٠-٩]/g, (c) => map[c] || c)
    .replace(/\D/g, "");
}

export function formatDuration(seconds?: number | null, lang: string = SITE_CONFIG.lang): string {
  if (seconds === null || seconds === undefined || isNaN(seconds) || seconds <= 0) {
    return formatDigits("00:00", lang);
  }
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = Math.floor(seconds % 60);
  const ss = s < 10 ? `0${s}` : String(s);
  if (h > 0) {
    const mm = m < 10 ? `0${m}` : String(m);
    return formatDigits(`${h}:${mm}:${ss}`, lang);
  }
  return formatDigits(`${m}:${ss}`, lang);
}

export function formatCompactCount(num?: number | null, lang: string = SITE_CONFIG.lang): string {
  if (num === null || num === undefined || isNaN(num) || num < 0) {
    return formatDigits(0, lang);
  }
  if (lang === "fa") {
    if (num < 1000) return formatDigits(num, lang);
    if (num < 1_000_000) {
      const v = num / 1000;
      return `${formatDigits(v >= 100 ? Math.round(v) : Math.round(v * 10) / 10, lang)} هزار`;
    }
    if (num < 1_000_000_000) {
      const v = num / 1_000_000;
      return `${formatDigits(v >= 100 ? Math.round(v) : Math.round(v * 10) / 10, lang)} میلیون`;
    }
    const v = num / 1_000_000_000;
    return `${formatDigits(v >= 100 ? Math.round(v) : Math.round(v * 10) / 10, lang)} میلیارد`;
  }
  return new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 }).format(num);
}

export function formatLocalizedDate(dateStr?: string | null, locale: string = SITE_CONFIG.locale.replace("_", "-")): string {
  if (!dateStr) return "";
  try {
    const d = new Date(dateStr);
    if (isNaN(d.getTime())) return "";
    return new Intl.DateTimeFormat(locale, {
      year: "numeric",
      month: "long",
      day: "numeric",
    }).format(d);
  } catch {
    return "";
  }
}
```

## 8. `src/app/layout.tsx` (Zero-Flash Theme + LocalFont + Guards)

```tsx
import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import "@/lib/dom-guard";
import "./globals.css";
import { SITE_CONFIG, versionedAsset } from "@/lib/constants";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { ServiceWorkerRegister } from "@/components/pwa/ServiceWorkerRegister";
import { ZoomGuard } from "@/components/layout/ZoomGuard";

const sansFont = localFont({
  src: [
    { path: "../fonts/AppSans-Regular.woff2", weight: "400", style: "normal" },
    { path: "../fonts/AppSans-Medium.woff2", weight: "500", style: "normal" },
    { path: "../fonts/AppSans-Bold.woff2", weight: "700", style: "normal" },
  ],
  variable: "--font-sans-local",
  display: "swap",
});

export const viewport: Viewport = {
  themeColor: "#000000",
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
  userScalable: false,
  viewportFit: "cover",
};

export const metadata: Metadata = {
  metadataBase: new URL(SITE_CONFIG.url),
  title: { default: SITE_CONFIG.title, template: `%s | ${SITE_CONFIG.name}` },
  description: SITE_CONFIG.description,
  applicationName: SITE_CONFIG.name,
  appleWebApp: {
    capable: true,
    statusBarStyle: "black-translucent",
    title: SITE_CONFIG.name,
  },
  formatDetection: { telephone: false },
  icons: {
    icon: [
      { url: versionedAsset("/favicon.ico"), sizes: "32x32" },
      { url: versionedAsset("/favicon.png"), sizes: "32x32", type: "image/png" },
      { url: versionedAsset("/icons/icon-192x192.png"), sizes: "192x192", type: "image/png" },
      { url: versionedAsset("/icons/icon-512x512.png"), sizes: "512x512", type: "image/png" },
    ],
    apple: [{ url: versionedAsset("/apple-touch-icon.png"), sizes: "180x180", type: "image/png" }],
  },
  openGraph: {
    type: "website",
    locale: SITE_CONFIG.locale,
    url: SITE_CONFIG.url,
    siteName: SITE_CONFIG.name,
    title: SITE_CONFIG.title,
    description: SITE_CONFIG.description,
    images: [{ url: versionedAsset("/og-image.png"), width: 1200, height: 630, alt: SITE_CONFIG.title }],
  },
  manifest: "/manifest.webmanifest",
  other: { google: "notranslate", "mobile-web-app-capable": "yes" },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang={SITE_CONFIG.lang}
      dir={SITE_CONFIG.dir}
      suppressHydrationWarning
      className={`dark notranslate ${sansFont.variable}`}
      translate="no"
    >
      <head>
        <meta name="google" content="notranslate" />
        <script
          dangerouslySetInnerHTML={{
            __html: `
              (function() {
                try {
                  var saved = localStorage.getItem('${SITE_CONFIG.themeStorageKey}');
                  var isDark = saved ? (saved === 'dark') : true;
                  var color = isDark ? '#000000' : '#F8F9FA';
                  if (isDark) {
                    document.documentElement.classList.add('dark');
                    document.documentElement.setAttribute('data-theme', 'dark');
                  } else {
                    document.documentElement.classList.remove('dark');
                    document.documentElement.removeAttribute('data-theme');
                  }
                  var metas = document.querySelectorAll('meta[name="theme-color"]');
                  for (var i = 0; i < metas.length; i++) {
                    metas[i].removeAttribute('media');
                    metas[i].setAttribute('content', color);
                  }
                } catch (e) {}
              })();
            `,
          }}
        />
      </head>
      <body
        suppressHydrationWarning
        className={`${sansFont.variable} font-sans min-h-screen notranslate`}
        translate="no"
      >
        <ServiceWorkerRegister />
        <ZoomGuard />
        <div className="mobile-app-shell">
          <Header />
          <main className="screen-scroll-body flex-1">{children}</main>
          <BottomNav />
        </div>
      </body>
    </html>
  );
}
```
