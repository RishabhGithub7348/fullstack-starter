# Starter frontend — Next.js (standalone).
FROM node:20-slim AS builder
WORKDIR /app
RUN npm install -g pnpm@9

COPY package.json pnpm-lock.yaml* ./
RUN pnpm install

COPY . .

ARG GATEWAY_URL="http://localhost:8000"
ARG NEXT_PUBLIC_APP_URL="http://localhost:3000"
ARG SESSION_COOKIE_NAME="session_token"
ENV GATEWAY_URL=$GATEWAY_URL \
    NEXT_PUBLIC_APP_URL=$NEXT_PUBLIC_APP_URL \
    SESSION_COOKIE_NAME=$SESSION_COOKIE_NAME \
    NEXT_TELEMETRY_DISABLED=1
RUN pnpm run build

FROM node:20-slim AS runner
WORKDIR /app
ENV NODE_ENV=production \
    GATEWAY_URL="http://localhost:8000" \
    SESSION_COOKIE_NAME="session_token" \
    NEXT_TELEMETRY_DISABLED=1

COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

ENV PORT=8080
EXPOSE 8080
CMD ["node", "server.js"]
