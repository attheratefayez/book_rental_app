# ---- Build stage ----
FROM node:20-bookworm AS builder
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm config set fetch-retries 3 && \
    npm config set fetch-timeout 30000 && \
    npm install --no-audit --no-fund

COPY tsconfig.json tsconfig.node.json vite.config.ts tailwind.config.ts postcss.config.js components.json index.html ./
COPY public ./public
COPY src ./src

RUN npm run build

# ---- Serve stage ----
FROM nginx:1.25-bookworm
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
