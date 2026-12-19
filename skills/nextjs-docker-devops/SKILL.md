---
name: nextjs-docker-devops
description: >-
  Containerize Next.js 15+ standalone applications using multi-stage node:22-alpine
  Dockerfiles, non-root nextjs user execution, wget healthchecks, Dockerfile.dev
  with Watchpack polling, .dockerignore hygiene, and multi-environment Docker
  Compose (base/override/prod) with host.docker.internal SSR routing, tmpfs /tmp,
  and log rotation. Use when creating or updating Dockerfiles or Compose files.
---

# Next.js Docker & Docker Compose Standards

Build slim, reproducible, least-privilege Next.js standalone containers that work identically on Windows/macOS local development and Linux production servers.

## Core Container Rules

1. **Require `output: "standalone"` & `.dockerignore`**:
   - Exclude `Dockerfile*`, `docker-compose*.yml`, `.dockerignore`, `node_modules`, `.next`, `.git`, `.env*.local`, `*.log`, and `docs` from build contexts.
2. **Multi-Stage Production `Dockerfile`**:
   - Use `node:22-alpine` with `libc6-compat` in `deps` for native SWC/Sharp compatibility on musl Alpine.
   - Install strictly from lockfile with `npm ci`.
   - Pass build-time `ARG NEXT_PUBLIC_*` variables in `builder` before `npm run build` (`NEXT_TELEMETRY_DISABLED=1`).
   - Copy `public`, `.next/standalone`, and `.next/static` into a clean `runner` stage owned by non-root `nextjs:nodejs` (`uid/gid 1001`), ensuring `.next/cache` is writable.
   - Configure `HOSTNAME="0.0.0.0"`, `__NEXT_PRIVATE_ORIGIN="http://127.0.0.1:3000"`, `HEALTHCHECK` using `wget --spider http://127.0.0.1:3000/`, and `CMD ["node", "server.js"]`.
3. **Local Development (`Dockerfile.dev` + `docker-compose.override.yml`)**:
   - Bind-mount `.:/app` alongside named volumes for `/app/node_modules` and `/app/.next` so host edits hot-reload without clobbering container dependencies.
   - Set `WATCHPACK_POLLING=true` for reliable file watching on Windows/WSL2.
   - Add `extra_hosts: ["host.docker.internal:host-gateway"]` and `INTERNAL_API_BASE_URL` so SSR requests inside Docker reach a host or sibling backend container cleanly.
4. **Production Hardening (`docker-compose.prod.yml`)**:
   - Set unique `name: <project-slug>` / container / volume names to avoid cross-project collisions.
   - Mount a persistent named volume on `/app/.next/cache` for ISR/image cache continuity.
   - Mount `tmpfs: ["/tmp:noexec,nosuid,nodev"]`, set `restart: always`, `json-file` log rotation (`max-size: "10m"`, `max-file: "3"`), and healthcheck.

## Detailed Templates

- Complete `.dockerignore`, `.env.example`, `Dockerfile`, `Dockerfile.dev`, `docker-compose.yml`, `docker-compose.override.yml`, and `docker-compose.prod.yml`: [references/docker-compose-templates.md](./references/docker-compose-templates.md)

## Verification

```bash
docker compose config --quiet
docker compose -f docker-compose.yml -f docker-compose.prod.yml config --quiet
docker compose build frontend
```
