# Static Astro build served by nginx.
# Official Astro docs state static sites do not need a Node adapter.
# Astro currently requires Node.js v22.12.0 or higher.

FROM node:22-alpine AS build
WORKDIR /app
RUN apk add --no-cache python3

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run self-check
RUN npm run build

FROM nginx:1.27-alpine AS runtime
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
