FROM library/node:24.15.0-bookworm-slim@sha256:4e6b70dd6cbfc88c8157ba19aa3d9f9cce6ba4703576d55459e45efcbc9c5f5d AS development
WORKDIR /app
# Debian's security fixes, applied at build time: the pinned base predates them (ADR-0089).
RUN apt-get update && apt-get upgrade -y --no-install-recommends && rm -rf /var/lib/apt/lists/*
# The image uses corepack's pnpm only; the base image's bundled npm (and its own tar, sigstore
# and pacote) is removed so the scan covers what runs (ADR-0089).
RUN corepack enable && corepack prepare pnpm@10.34.9 --activate \
 && rm -rf /usr/local/lib/node_modules/npm /usr/local/bin/npm /usr/local/bin/npx
COPY --chown=node:node package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY --chown=node:node apps/web/package.json apps/web/package.json
RUN chown node:node /app
USER node
RUN pnpm install --frozen-lockfile
COPY --chown=node:node apps/web apps/web
EXPOSE 5173
CMD ["pnpm", "--filter", "@floatchat/web", "dev"]
FROM development AS build
RUN pnpm --filter @floatchat/web build
