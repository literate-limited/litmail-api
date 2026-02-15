FROM node:18-alpine

WORKDIR /app

# Copy package files first (relative to build context which is ./dashboard)
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm install --legacy-peer-deps

# Copy source code
COPY . .

# Build Next.js
RUN npm run build

# Expose port
EXPOSE 3000

# Start server using npm
CMD ["npm", "start"]
