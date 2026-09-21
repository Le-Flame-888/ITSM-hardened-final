# --- Build stage -------------------------------------------------------
FROM node:18-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# Vite inlines VITE_* env vars at build time, not at container runtime —
# there is no server-side process to read a runtime env var from once this
# becomes a static bundle. Must be supplied via `docker build --build-arg`
# (docker-compose.yml wires this to the VITE_API_URL env var).
ARG VITE_API_URL
ENV VITE_API_URL=${VITE_API_URL}
RUN npm run build

# --- Dev stage (local development ONLY — never deploy this) --------------
# Used exclusively via docker-compose.dev.yml, with the source bind-mounted
# in over top of this layer for live reload. Never built/pushed as a
# deployable image.
FROM node:18-alpine AS dev

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# --- Runtime stage -------------------------------------------------------
# A production frontend is a static build served by a real web server —
# never `npm run dev` / the Vite dev server, which has no build
# optimizations, ships source maps and dev tooling, and is not designed to
# be internet-facing.
FROM nginxinc/nginx-unprivileged:1.27-alpine AS runtime

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

# nginxinc/nginx-unprivileged already runs as a non-root user and listens
# on unprivileged ports by default.
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -qO- http://127.0.0.1:8080/ >/dev/null 2>&1 || exit 1

CMD ["nginx", "-g", "daemon off;"]
