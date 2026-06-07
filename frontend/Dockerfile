FROM node:22-alpine AS deps
WORKDIR /app

# Install workspace deps
COPY package.json /app/package.json
COPY frontend/package.json /app/frontend/package.json
COPY shared/package.json /app/shared/package.json
RUN npm install

FROM node:22-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules /app/node_modules
COPY --from=deps /app/package.json /app/package.json
COPY --from=deps /app/frontend/package.json /app/frontend/package.json
COPY --from=deps /app/shared/package.json /app/shared/package.json

COPY shared /app/shared
COPY frontend /app/frontend

ARG NEXT_PUBLIC_API_BASE_URL
ENV NEXT_PUBLIC_API_BASE_URL=$NEXT_PUBLIC_API_BASE_URL

RUN npm -w shared run build
RUN npm -w frontend run build

FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production

# Next.js standalone output
COPY --from=builder /app/frontend/.next/standalone /app/
COPY --from=builder /app/frontend/.next/static /app/frontend/.next/static
COPY --from=builder /app/frontend/public /app/frontend/public

EXPOSE 3000
ENV PORT=3000

CMD ["node", "frontend/server.js"]

