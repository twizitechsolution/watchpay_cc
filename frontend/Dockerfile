# Stage 1: Compile React client
FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Stage 2: Serve static compilation via Nginx reverse proxy
FROM nginx:1.23-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
# Copy custom nginx routing reverse-proxy config
COPY nginx/default.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
