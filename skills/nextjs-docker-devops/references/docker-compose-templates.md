# Docker & Compose Templates for Next.js Standalone

Replace `<project_slug>` with a lowercase underscore project identifier.

## 1. `.dockerignore`

```text
Dockerfile*
docker-compose*.yml
.dockerignore
node_modules
.next
.git
.gitignore
README.md
docs
.env.local
.env*.local
*.log
npm-debug.log*
.agents
```

## 2. `.env.example`

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
INTERNAL_API_BASE_URL=http://host.docker.internal:8000
NEXT_PUBLIC_SITE_URL=http://localhost:3000
NEXT_PUBLIC_ASSET_VERSION=1
NEXT_PUBLIC_SW_VERSION=v1.0.0
REVALIDATION_SECRET=change-me-in-production
```

## 3. `Dockerfile` (Production Multi-Stage Standalone)

```dockerfile
FROM node:22-alpine AS base

FROM base AS deps
RUN apk add --no-cache libc6-compat
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm ci

FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .

ENV NEXT_TELEMETRY_DISABLED=1
ENV NODE_ENV=production

ARG NEXT_PUBLIC_API_BASE_URL
ARG NEXT_PUBLIC_SITE_URL
ARG NEXT_PUBLIC_ASSET_VERSION=1
ARG NEXT_PUBLIC_SW_VERSION=v1.0.0
ENV NEXT_PUBLIC_API_BASE_URL=$NEXT_PUBLIC_API_BASE_URL
ENV NEXT_PUBLIC_SITE_URL=$NEXT_PUBLIC_SITE_URL
ENV NEXT_PUBLIC_ASSET_VERSION=$NEXT_PUBLIC_ASSET_VERSION
ENV NEXT_PUBLIC_SW_VERSION=$NEXT_PUBLIC_SW_VERSION

RUN npm run build

FROM base AS runner
WORKDIR /app

ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1

RUN addgroup --system --gid 1001 nodejs && adduser --system --uid 1001 nextjs

COPY --from=builder --chown=nextjs:nodejs /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

RUN mkdir -p .next/cache && chown -R nextjs:nodejs .next

USER nextjs
EXPOSE 3000

ENV PORT=3000
ENV HOSTNAME="0.0.0.0"
ENV __NEXT_PRIVATE_ORIGIN="http://127.0.0.1:3000"

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://127.0.0.1:3000/ || exit 1

CMD ["node", "server.js"]
```

## 4. `Dockerfile.dev`

```dockerfile
FROM node:22-alpine
RUN apk add --no-cache libc6-compat
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"
ENV NODE_ENV=development
EXPOSE 3000
CMD ["npm", "run", "dev"]
```

## 5. `docker-compose.yml`, `docker-compose.override.yml`, `docker-compose.prod.yml`

```yaml
# docker-compose.yml
name: <project_slug>_frontend
services:
  frontend:
    image: <project_slug>_frontend:latest
    build:
      context: .
      dockerfile: Dockerfile
    container_name: <project_slug>_frontend
    env_file:
      - .env
    environment:
      - NODE_ENV=production
      - PORT=3000
      - HOSTNAME=0.0.0.0
      - __NEXT_PRIVATE_ORIGIN=http://127.0.0.1:3000
      - INTERNAL_API_BASE_URL=${INTERNAL_API_BASE_URL:-http://host.docker.internal:8000}
    extra_hosts:
      - "host.docker.internal:host-gateway"
    ports:
      - "${FRONTEND_PORT:-3000}:3000"
    restart: unless-stopped
```

```yaml
# docker-compose.override.yml (Local Dev)
services:
  frontend:
    image: <project_slug>_frontend:dev
    build:
      context: .
      dockerfile: Dockerfile.dev
    container_name: <project_slug>_frontend_dev
    environment:
      - NODE_ENV=development
      - WATCHPACK_POLLING=true
    volumes:
      - .:/app
      - <project_slug>_node_modules:/app/node_modules
      - <project_slug>_next_dev:/app/.next
    command: npm run dev

volumes:
  <project_slug>_node_modules:
  <project_slug>_next_dev:
```

```yaml
# docker-compose.prod.yml
services:
  frontend:
    build:
      context: .
      dockerfile: Dockerfile
      args:
        NEXT_PUBLIC_API_BASE_URL: ${NEXT_PUBLIC_API_BASE_URL:-http://127.0.0.1:8000}
        NEXT_PUBLIC_SITE_URL: ${NEXT_PUBLIC_SITE_URL:-http://localhost:3000}
        NEXT_PUBLIC_ASSET_VERSION: ${NEXT_PUBLIC_ASSET_VERSION:-1}
        NEXT_PUBLIC_SW_VERSION: ${NEXT_PUBLIC_SW_VERSION:-v1.0.0}
    container_name: <project_slug>_frontend_prod
    volumes:
      - <project_slug>_next_cache:/app/.next/cache
    tmpfs:
      - /tmp:noexec,nosuid,nodev
    restart: always
    healthcheck:
      test: ["CMD-SHELL", "wget --no-verbose --tries=1 --spider http://127.0.0.1:3000/ || exit 1"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 20s
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

volumes:
  <project_slug>_next_cache:
```
