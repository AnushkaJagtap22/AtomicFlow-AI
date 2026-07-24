FROM node:20-alpine AS base
WORKDIR /app
COPY package*.json ./
RUN npm ci --legacy-peer-deps
COPY . .
FROM base AS production
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
FROM base AS development
EXPOSE 3000
CMD ["npm", "run", "dev"]
