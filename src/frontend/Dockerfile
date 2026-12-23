# Stage 1: install the dependencies and build the application
FROM node:24-slim AS build
# Same Bun version as packageManager in package.json
RUN npm install --global bun@1.5.0
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /app
# Dependency files first: this layer is only rebuilt when they change
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile
COPY . .
RUN bun run build

# Stage 2: runtime image, with only the compiled application
FROM node:24-slim AS final
ARG VERSION=0.1.0
LABEL org.opencontainers.image.title="Hospital Management frontend" \
      org.opencontainers.image.description="Web interface of the hospital management application" \
      org.opencontainers.image.version="$VERSION" \
      org.opencontainers.image.source="https://github.com/IbaiZJ/Algebra-Applied-DevOps" \
      org.opencontainers.image.licenses="MIT"
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 HOSTNAME=0.0.0.0 PORT=3000
WORKDIR /app
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
COPY --from=build --chown=node:node /app/public ./public
USER node
EXPOSE 3000
ENTRYPOINT ["node", "server.js"]
