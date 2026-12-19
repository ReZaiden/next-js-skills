# Design Tokens, Shell CSS & Navigation Components

## 1. Core `src/app/globals.css` Foundation

Customize only `--color-primary*` and `@font-face` blocks per project. Keep all structural, theme, capsule, and modal tokens intact.

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --radius-xs: 6px;
  --radius-sm: 10px;
  --radius-default: 14px;
  --radius-md: 16px;
  --radius-lg: 20px;
  --radius-xl: 24px;
  --radius-pill: 999px;

  --font-ui: var(--font-sans-local), -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --font-sans: var(--font-ui);
  --font-display: var(--font-display-local), var(--font-ui);

  --ease-apple: cubic-bezier(0.16, 1, 0.3, 1);
  --duration-quick: 180ms;
  --duration-normal: 260ms;
  --radius: 14px;
}

/* DARK THEME (Default - Apple OLED) */
[data-theme="dark"],
html.dark {
  --bg-scaffold: #000000;
  --bg-surface: #141416;
  --bg-card: #1C1C1E;
  --bg-card-secondary: #242426;
  --bg-card-pressed: #2C2C2E;

  --border-hairline: rgba(255, 255, 255, 0.10);
  --border-focus: var(--color-primary);

  --text-primary: #FFFFFF;
  --text-secondary: #8E8E93;
  --text-tertiary: #636366;

  /* Replace with project brand primary (dark mode friendly) */
  --color-primary: #D4627A;
  --color-primary-light: #E88299;
  --color-primary-container: rgba(212, 98, 122, 0.16);
  --color-primary-border: rgba(212, 98, 122, 0.35);

  --bg-capsule: rgba(28, 28, 30, 0.94);
  --bg-bottom-nav: rgba(20, 20, 22, 0.88);
  --shadow-floating: 0 10px 28px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(255, 255, 255, 0.08);

  /* shadcn/Tailwind HSL compat */
  --background: 0 0% 0%;
  --foreground: 0 0% 100%;
  --card: 240 4% 11%;
  --card-foreground: 0 0% 100%;
  --popover: 240 4% 11%;
  --popover-foreground: 0 0% 100%;
  --primary: 348 57% 61%;
  --primary-foreground: 0 0% 100%;
  --secondary: 240 3% 15%;
  --secondary-foreground: 0 0% 100%;
  --muted-hsl: 240 3% 48%;
  --muted-foreground: 240 3% 58%;
  --border: 240 4% 18%;
  --input: 240 4% 18%;
  --ring: 348 57% 61%;
}

/* LIGHT THEME (Clean Paper) */
[data-theme="light"],
html:not(.dark) {
  --bg-scaffold: #F8F9FA;
  --bg-surface: #F0F1F3;
  --bg-card: #FFFFFF;
  --bg-card-secondary: #F3F4F6;
  --bg-card-pressed: #E5E7EB;

  --border-hairline: #EDE9E3;
  --border-focus: var(--color-primary);

  --text-primary: #18181B;
  --text-secondary: #71717A;
  --text-tertiary: #A1A1AA;

  /* Replace with project brand primary (light mode accessible contrast) */
  --color-primary: #651326;
  --color-primary-light: #8E2D45;
  --color-primary-container: rgba(101, 19, 38, 0.08);
  --color-primary-border: rgba(101, 19, 38, 0.22);

  --bg-capsule: rgba(255, 255, 255, 0.96);
  --bg-bottom-nav: rgba(255, 255, 255, 0.92);
  --shadow-floating: 0 8px 24px rgba(0, 0, 0, 0.08), 0 0 0 1px rgba(0, 0, 0, 0.05);

  --background: 210 20% 98%;
  --foreground: 240 10% 4%;
  --card: 0 0% 100%;
  --card-foreground: 240 10% 4%;
  --popover: 0 0% 100%;
  --popover-foreground: 240 10% 4%;
  --primary: 348 68% 24%;
  --primary-foreground: 0 0% 100%;
  --secondary: 220 14% 96%;
  --secondary-foreground: 240 6% 10%;
  --border: 38 20% 91%;
  --input: 38 20% 91%;
  --ring: 348 68% 24%;
}

*, *::before, *::after {
  box-sizing: border-box;
  -webkit-tap-highlight-color: transparent;
}

html {
  background-color: var(--bg-scaffold);
  touch-action: manipulation;
}

body {
  font-family: var(--font-ui);
  background-color: var(--bg-scaffold);
  color: var(--text-primary);
  min-height: 100vh;
  min-height: 100dvh;
  overflow-x: hidden;
  overflow-y: auto;
  -webkit-font-smoothing: antialiased;
  touch-action: manipulation;
  transition: background-color var(--duration-normal) var(--ease-apple);
}

input, textarea, select, button {
  font-family: var(--font-ui) !important;
}

input::placeholder, textarea::placeholder {
  font-family: var(--font-ui) !important;
}

button {
  border: none;
  background: transparent;
  color: inherit;
  cursor: pointer;
  outline: none;
  transition: transform var(--duration-quick) var(--ease-apple),
              opacity var(--duration-quick) var(--ease-apple);
}

button:active {
  transform: scale(0.96);
  opacity: 0.88;
}

/* Profile A (Default): Seamless 440px Mobile-First App Shell */
.mobile-app-shell {
  position: relative;
  width: 100%;
  max-width: 440px;
  min-height: 100vh;
  min-height: 100dvh;
  margin: 0 auto;
  background-color: var(--bg-scaffold);
  display: flex;
  flex-direction: column;
  transition: background-color var(--duration-normal) var(--ease-apple);
}

/* Profile B (Opt-In): Wide Responsive Desktop Container */
.desktop-app-shell {
  position: relative;
  width: 100%;
  max-width: 1200px;
  min-height: 100vh;
  min-height: 100dvh;
  margin: 0 auto;
  background-color: var(--bg-scaffold);
  display: flex;
  flex-direction: column;
}

.screen-scroll-body {
  flex: 1;
  width: 100%;
  padding-top: calc(66px + env(safe-area-inset-top, 0px));
  padding-bottom: calc(96px + env(safe-area-inset-bottom, 0px));
  padding-inline-start: calc(16px + env(safe-area-inset-left, 0px));
  padding-inline-end: calc(16px + env(safe-area-inset-right, 0px));
}

/* Fixed Edge-to-Edge Header (< 640px) */
.screen-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  width: 100%;
  height: calc(56px + env(safe-area-inset-top, 0px));
  padding-top: env(safe-area-inset-top, 0px);
  padding-inline: 16px;
  background: var(--bg-scaffold);
  border-bottom: 0.8px solid var(--border-hairline);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 50;
  transition: background-color var(--duration-normal) var(--ease-apple),
              border-color var(--duration-normal) var(--ease-apple);
}

.header-page-title {
  font-size: 17px;
  font-weight: 700;
  color: var(--text-primary);
}

.header-icon-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-primary);
}

/* Fixed Edge-to-Edge Bottom Navigation (< 640px) */
.bottom-nav-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  width: 100%;
  height: 64px;
  background: var(--bg-bottom-nav);
  border-top: 0.8px solid var(--border-hairline);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  display: flex;
  align-items: center;
  justify-content: space-around;
  z-index: 48;
  padding: 0 10px;
  padding-bottom: env(safe-area-inset-bottom, 4px);
}

/* Desktop Floating Capsule Transition (>= 640px) for Profile A */
@media (min-width: 640px) {
  .mobile-app-shell .screen-scroll-body {
    padding: 78px 18px 110px 18px;
  }

  .screen-header {
    top: 14px;
    left: 50%;
    right: auto;
    transform: translateX(-50%);
    width: calc(100% - 28px);
    max-width: 440px;
    height: 52px;
    border-radius: var(--radius-pill);
    background: var(--bg-capsule);
    border: 1px solid var(--border-hairline);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    box-shadow: var(--shadow-floating);
  }

  .bottom-nav-bar {
    bottom: 14px;
    left: 50%;
    right: auto;
    transform: translateX(-50%);
    width: calc(100% - 28px);
    max-width: 440px;
    height: 60px;
    border-radius: var(--radius-pill);
    background: var(--bg-capsule);
    border: 1px solid var(--border-hairline);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    box-shadow: var(--shadow-floating);
    padding-bottom: 0;
  }
}

.nav-tab {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  height: 100%;
  color: var(--text-secondary);
  transition: color var(--duration-quick) var(--ease-apple);
}

.nav-tab.active {
  color: var(--color-primary);
}

.tab-label {
  font-size: 10.5px;
  font-weight: 600;
}

/* Floating Top Toast Pill */
.app-toast {
  position: fixed;
  top: 76px;
  left: 50%;
  transform: translateX(-50%) translateY(-20px);
  background-color: var(--bg-card);
  border: 1px solid var(--border-hairline);
  color: var(--text-primary);
  padding: 8px 24px;
  min-width: 240px;
  max-width: calc(100vw - 32px);
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-pill);
  font-size: 11.5px;
  font-weight: 600;
  line-height: 1.4;
  box-shadow: var(--shadow-floating);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  opacity: 0;
  pointer-events: none;
  z-index: 9999;
  transition: all var(--duration-quick) var(--ease-apple);
}

.app-toast.visible {
  transform: translateX(-50%) translateY(0);
  opacity: 1;
}

/* Touch Hover Safeguard */
@media (hover: hover) and (pointer: fine) and (min-width: 768px) {
  .header-icon-btn:hover {
    background-color: var(--bg-card-secondary);
  }
}

@media (hover: none), (pointer: coarse), (max-width: 767.98px) {
  button:hover,
  a:hover,
  [role="button"]:hover {
    transform: none;
  }
}

/* Modal & Bottom Sheet Animations */
@keyframes slideUpSheet {
  from { transform: translateY(100%); opacity: 0.6; }
  to { transform: translateY(0); opacity: 1; }
}
@keyframes slideDownSheet {
  from { transform: translateY(0); opacity: 1; }
  to { transform: translateY(100%); opacity: 0.9; }
}
@keyframes fadeInBackdrop { from { opacity: 0; } to { opacity: 1; } }
@keyframes fadeOutBackdrop { from { opacity: 1; } to { opacity: 0; } }
@keyframes modalZoomIn {
  from { opacity: 0; transform: scale(0.96); }
  to { opacity: 1; transform: scale(1); }
}

.animate-slide-up-sheet { animation: slideUpSheet 0.32s var(--ease-apple) forwards; }
.animate-slide-down-sheet { animation: slideDownSheet 0.25s cubic-bezier(0.4, 0, 0.7, 0.2) forwards; }
.animate-fade-in-backdrop { animation: fadeInBackdrop 0.22s ease-out forwards; }
.animate-fade-out-backdrop { animation: fadeOutBackdrop 0.22s ease-in forwards; }
.animate-in.zoom-in-95 { animation: modalZoomIn 0.2s var(--ease-apple) forwards !important; }
```

## 2. CSS-Only Theme-Aware `<BrandLogo>`

```tsx
import React from "react";
import { SITE_CONFIG, versionedAsset } from "@/lib/constants";

export interface BrandLogoProps {
  className?: string;
  variant?: "icon" | "wordmark" | "full";
  colorMode?: "auto" | "light" | "dark";
  width?: number;
  height?: number;
  alt?: string;
}

export const BrandLogo: React.FC<BrandLogoProps> = ({
  className = "",
  variant = "icon",
  colorMode = "auto",
  width,
  height,
  alt = SITE_CONFIG.name,
}) => {
  const paths = {
    icon: { light: "/logo.png", dark: "/logo-dark.png" },
    wordmark: { light: "/logo-wordmark.png", dark: "/logo-wordmark-dark.png" },
    full: { light: "/logo-full.png", dark: "/logo-full-dark.png" },
  }[variant];

  const lightSrc = versionedAsset(paths.light);
  const darkSrc = versionedAsset(paths.dark);
  const h = height ?? (variant === "icon" ? 48 : 28);
  const w = width ?? (variant === "icon" ? 48 : undefined);
  const style: React.CSSProperties = { ...(w ? { width: w } : {}), height: h };

  if (colorMode === "light") {
    return <img src={lightSrc} alt={alt} width={w} height={h} style={style} className={`object-contain select-none ${className}`} />;
  }
  if (colorMode === "dark") {
    return <img src={darkSrc} alt={alt} width={w} height={h} style={style} className={`object-contain select-none ${className}`} />;
  }

  return (
    <span className={`inline-flex items-center justify-center ${className}`} style={style}>
      <img src={lightSrc} alt={alt} width={w} height={h} className="block dark:hidden object-contain select-none w-full h-full" />
      <img src={darkSrc} alt={alt} width={w} height={h} className="hidden dark:block object-contain select-none w-full h-full" />
    </span>
  );
};
```

## 3. `Header.tsx` (Dead-Center Title + Theme Toggle + Back Button)

```tsx
"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Moon, Sun, ChevronLeft } from "lucide-react";
import { SITE_CONFIG } from "@/lib/constants";
import { BrandLogo } from "@/components/common/BrandLogo";
import { PwaInstallButton } from "@/components/pwa/PwaInstallButton";

function syncThemeColorMeta(theme: "dark" | "light") {
  if (typeof document === "undefined") return;
  const color = theme === "dark" ? "#000000" : "#F8F9FA";
  document.querySelectorAll('meta[name="theme-color"]').forEach((meta) => {
    meta.removeAttribute("media");
    meta.setAttribute("content", color);
  });
}

export const Header: React.FC = () => {
  const pathname = usePathname();
  const router = useRouter();
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const isHome = pathname === "/";

  useEffect(() => {
    try {
      const saved = localStorage.getItem(SITE_CONFIG.themeStorageKey);
      if (saved === "light" || saved === "dark") {
        setTheme(saved);
        document.documentElement.classList.toggle("dark", saved === "dark");
        if (saved === "dark") document.documentElement.setAttribute("data-theme", "dark");
        else document.documentElement.removeAttribute("data-theme");
        syncThemeColorMeta(saved);
        return;
      }
    } catch {}
    const initial = document.documentElement.classList.contains("dark") ? "dark" : "light";
    setTheme(initial);
    syncThemeColorMeta(initial);
  }, []);

  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    try { localStorage.setItem(SITE_CONFIG.themeStorageKey, next); } catch {}
    document.documentElement.classList.toggle("dark", next === "dark");
    if (next === "dark") document.documentElement.setAttribute("data-theme", "dark");
    else document.documentElement.removeAttribute("data-theme");
    syncThemeColorMeta(next);
  };

  return (
    <header className="screen-header relative">
      <div className="flex items-center justify-start min-w-[40px] z-10">
        {isHome ? (
          <PwaInstallButton />
        ) : (
          <button
            type="button"
            className="header-icon-btn"
            onClick={() => router.back()}
            aria-label="Back"
          >
            <ChevronLeft size={22} strokeWidth={2.5} className="rtl:rotate-180" />
          </button>
        )}
      </div>

      <div className="absolute left-1/2 -translate-x-1/2 top-0 bottom-0 flex items-center justify-center max-w-[65%] pointer-events-none">
        {isHome ? (
          <Link href="/" className="pointer-events-auto flex items-center justify-center">
            <BrandLogo variant="wordmark" height={26} className="h-6 sm:h-7 w-auto" />
          </Link>
        ) : (
          <h1 className="header-page-title font-bold truncate text-center">
            {/* Map pathname to localized page title */}
            {SITE_CONFIG.name}
          </h1>
        )}
      </div>

      <div className="flex items-center justify-end min-w-[40px] z-10">
        <button
          type="button"
          onClick={toggleTheme}
          className="header-icon-btn text-[var(--color-primary)]"
          aria-label="Toggle theme"
        >
          {theme === "dark" ? <Sun size={20} strokeWidth={2} /> : <Moon size={20} strokeWidth={2} />}
        </button>
      </div>
    </header>
  );
};
```
