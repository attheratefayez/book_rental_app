# ---- Build stage ----
FROM node:20-alpine AS builder
WORKDIR /app

COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm config set fetch-retries 5 && \
    npm config set fetch-timeout 60000 && \
    npm install --prefer-offline

COPY tsconfig.json tsconfig.node.json vite.config.ts tailwind.config.ts postcss.config.js components.json index.html ./
COPY public ./public
COPY src ./src

RUN npm run build

# ---- Serve stage ----
FROM nginx:1.25-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
