#!/usr/bin/env python3
"""Static checker for Next.js Mobile-First UI/UX & Engineering standard compliance."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import re
import sys

LEGACY_TOKEN_RE = re.compile(
    r"var\(\s*--(wine|paper|line|gold|cream-bg|ink|muted)\b(?![-\w])"
)
HARDCODED_VER_RE = re.compile(r"""["'`][^"'`]*\?v=\d+(?:\.\d+)*["'`]""")
DIRECT_FETCH_RE = re.compile(r"\bfetch\s*\(")
DIRECTIONAL_TW_RE = re.compile(r"\b(ml|mr|pl|pr)-\d+|\btext-(left|right)\b")
IGNORE_BUILD_RE = re.compile(r"\b(ignoreDuringBuilds|ignoreBuildErrors)\s*:\s*true\b")

SKIP_DIRS = frozenset({"node_modules", ".next", ".git", "dist", "build", "coverage"})


@dataclass(frozen=True)
class Violation:
    file: str
    line: int
    code: str
    severity: str
    message: str


def iter_project_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        base = Path(dirpath)
        for fname in sorted(filenames):
            path = base / fname
            if path.suffix in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".css"}:
                files.append(path)
    return files


def check_next_config(path: Path, rel: str) -> list[Violation]:
    violations: list[Violation] = []
    text = path.read_text(encoding="utf-8", errors="ignore")
    for idx, line in enumerate(text.splitlines(), start=1):
        if IGNORE_BUILD_RE.search(line):
            violations.append(
                Violation(
                    file=rel,
                    line=idx,
                    code="NJS003",
                    severity="HIGH",
                    message="Build gate suppression (`ignoreDuringBuilds` / `ignoreBuildErrors: true`) is forbidden.",
                )
            )
    if "output:" not in text or "standalone" not in text:
        violations.append(
            Violation(
                file=rel,
                line=1,
                code="NJS011",
                severity="MEDIUM",
                message="next.config should set `output: \"standalone\"` for production Docker builds.",
            )
        )
    return violations


def check_tailwind_config(path: Path, rel: str) -> list[Violation]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    violations: list[Violation] = []
    if "hoverOnlyWhenSupported" not in text:
        violations.append(
            Violation(
                file=rel,
                line=1,
                code="NJS008",
                severity="MEDIUM",
                message="Enable `future: { hoverOnlyWhenSupported: true }` and touch-safe `hover` variant in Tailwind config.",
            )
        )
    return violations


def check_globals_css(path: Path, rel: str) -> list[Violation]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    violations: list[Violation] = []

    in_hover_media = False
    brace_depth = 0
    media_start_depth = 0

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("/*") or stripped.startswith("*"):
            continue

        if LEGACY_TOKEN_RE.search(line):
            violations.append(
                Violation(
                    file=rel,
                    line=idx,
                    code="NJS001",
                    severity="HIGH",
                    message="Legacy CSS token referenced; migrate to semantic `--bg-*`, `--text-*`, `--color-primary*`, or `--border-hairline`.",
                )
            )

        if "@media" in line and ("hover: hover" in line or "hover: none" in line or "pointer: fine" in line):
            in_hover_media = True
            media_start_depth = brace_depth

        brace_depth += line.count("{") - line.count("}")
        if in_hover_media and brace_depth <= media_start_depth and "}" in line:
            in_hover_media = False

        if ":hover" in line and not in_hover_media and "@custom-variant hover" not in line:
            violations.append(
                Violation(
                    file=rel,
                    line=idx,
                    code="NJS007",
                    severity="MEDIUM",
                    message="Unguarded `:hover` rule in CSS; wrap inside `@media (hover: hover) and (pointer: fine) and (min-width: 768px)`.",
                )
            )

    return violations


def check_layout_tsx(path: Path, rel: str) -> list[Violation]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    violations: list[Violation] = []
    checks = [
        ("dom-guard", "Import `@/lib/dom-guard` in RootLayout to protect React 19 from translator DOM mutations."),
        ("notranslate", "Add `notranslate` class / `translate=\"no\"` and google notranslate meta in RootLayout."),
        ("ZoomGuard", "Render `<ZoomGuard />` in RootLayout for native-app viewport feel."),
        ("ServiceWorkerRegister", "Render `<ServiceWorkerRegister />` in RootLayout for versioned PWA caching."),
    ]
    for needle, msg in checks:
        if needle not in text:
            violations.append(
                Violation(file=rel, line=1, code="NJS006", severity="HIGH", message=msg)
            )
    return violations


def check_ts_file(path: Path, rel: str) -> list[Violation]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    violations: list[Violation] = []
    name = path.name

    if "FilterDrawer" in name:
        violations.append(
            Violation(
                file=rel,
                line=1,
                code="NJS002",
                severity="HIGH",
                message="Legacy side FilterDrawer detected; use a Bottom Sheet modal instead.",
            )
        )

    is_ui_layer = "/app/" in f"/{rel}" or "/components/" in f"/{rel}"
    is_sw_register = name == "ServiceWorkerRegister.tsx"

    for idx, line in enumerate(lines, start=1):
        if LEGACY_TOKEN_RE.search(line):
            violations.append(
                Violation(
                    file=rel,
                    line=idx,
                    code="NJS001",
                    severity="HIGH",
                    message="Legacy CSS token referenced; use semantic tokens (`--bg-card`, `--color-primary`, `--border-hairline`).",
                )
            )

        if name != "constants.ts" and HARDCODED_VER_RE.search(line):
            violations.append(
                Violation(
                    file=rel,
                    line=idx,
                    code="NJS005",
                    severity="MEDIUM",
                    message="Hardcoded `?v=` asset version string; use `versionedAsset()` or `SW_VERSION` from `@/lib/constants`.",
                )
            )

        if is_ui_layer and not is_sw_register and DIRECT_FETCH_RE.search(line):
            violations.append(
                Violation(
                    file=rel,
                    line=idx,
                    code="NJS004",
                    severity="HIGH",
                    message="Direct `fetch()` inside UI/route layer; route API requests through `fetchApi()` in `@/lib/api-client`.",
                )
            )

        if path.suffix == ".tsx" and DIRECTIONAL_TW_RE.search(line) and 'dir="ltr"' not in line:
            violations.append(
                Violation(
                    file=rel,
                    line=idx,
                    code="NJS009",
                    severity="LOW",
                    message="Directional Tailwind utility (`ml-`/`mr-`/`pl-`/`pr-`/`text-left`/`text-right`); prefer logical `ms-`/`me-`/`ps-`/`pe-`/`text-start`/`text-end`.",
                )
            )

    if path.suffix == ".tsx" and ("Modal" in name or "Dialog" in name):
        if 'role="dialog"' not in text or "aria-modal" not in text:
            violations.append(
                Violation(
                    file=rel,
                    line=1,
                    code="NJS010",
                    severity="MEDIUM",
                    message="Modal/Dialog component missing `role=\"dialog\"` or `aria-modal=\"true\"`.",
                )
            )

    return violations


def scan(root: Path) -> list[Violation]:
    violations: list[Violation] = []
    for path in iter_project_files(root):
        rel = path.relative_to(root).as_posix()
        name = path.name
        if name.startswith("next.config."):
            violations.extend(check_next_config(path, rel))
        elif name.startswith("tailwind.config."):
            violations.extend(check_tailwind_config(path, rel))
        elif name == "globals.css":
            violations.extend(check_globals_css(path, rel))
        elif rel.endswith("app/layout.tsx"):
            violations.extend(check_layout_tsx(path, rel))
        elif path.suffix in {".ts", ".tsx"}:
            violations.extend(check_ts_file(path, rel))
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Next.js project against UI/UX & architecture rules.")
    parser.add_argument("target", nargs="?", default=".", help="Frontend project root (or src/ directory)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on MEDIUM/LOW violations as well")
    args = parser.parse_args()

    root = Path(args.target).resolve()
    if not root.exists():
        print(f"Target path does not exist: {root}", file=sys.stderr)
        return 2

    violations = scan(root)

    if args.json:
        print(json.dumps([asdict(v) for v in violations], indent=2))
    else:
        if not violations:
            print("OK: No design system or architecture violations found.")
        else:
            for v in violations:
                print(f"[{v.severity}] {v.code} {v.file}:{v.line} - {v.message}")
            print(f"\nTotal violations: {len(violations)}")

    has_blocking = any(v.severity in {"CRITICAL", "HIGH"} for v in violations)
    if has_blocking or (args.strict and violations):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
