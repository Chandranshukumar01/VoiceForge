# Multi-stage build for VoiceForge Landing
FROM node:20-alpine AS builder

# Set working directory
WORKDIR /app

# Copy package files
COPY package.json ./

# Install dependencies (use npm install since package-lock.json doesn't exist)
RUN npm install --legacy-peer-deps

# Copy source code
COPY . .

# Build the application
RUN npm run build 2>&1 | tee build.log

# Production stage
FROM node:20-alpine AS runner

WORKDIR /app

# Copy built application
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/build.log ./build.log

# Install production dependencies only
RUN npm install --legacy-peer-deps --omit=dev

# Expose port
EXPOSE 3000

# Start the application
CMD ["npm", "start"]
