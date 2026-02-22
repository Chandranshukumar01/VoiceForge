#!/bin/bash
# VoiceForge Universal - Quick Start Script
# This script sets up and starts the entire VoiceForge platform

set -e

echo "🎙️  VoiceForge Universal v4.0 - Quick Start"
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ docker-compose is not installed. Please install docker-compose first.${NC}"
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from template...${NC}"
    cat > .env <<EOF
# VoiceForge Environment Configuration
VOICEFORGE_SECRET_KEY=$(openssl rand -hex 32)
DATABASE_URL=postgresql://voiceforge:voiceforge@postgres:5432/voiceforge
REDIS_URL=redis://valkey:6379
VALKEY_URL=redis://valkey:6379
POSTGRES_USER=voiceforge
POSTGRES_PASSWORD=voiceforge
POSTGRES_DB=voiceforge
EOF
    echo -e "${GREEN}✅ Created .env file${NC}"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/postgres data/redis data/valkey data/models uploads exports
echo -e "${GREEN}✅ Directories created${NC}"

# Pull latest images
echo "🐳 Pulling Docker images..."
docker-compose pull

# Start services
echo "🚀 Starting VoiceForge services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database..."
sleep 10

# Run database migrations (if Alembic is initialized)
echo "🔄 Running database migrations..."
if docker-compose exec -T backend test -f alembic.ini 2>/dev/null; then
    docker-compose exec -T backend alembic upgrade head || echo "⚠️  Migration failed or Alembic not initialized. See backend/ALEMBIC_SETUP.md"
else
    echo "⚠️  Alembic not initialized. Skipping migrations. See backend/ALEMBIC_SETUP.md for setup instructions."
fi

# Health check
echo "🏥 Checking service health..."
sleep 5

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo ""
    echo -e "${GREEN}✅ VoiceForge is now running!${NC}"
    echo ""
    echo "📍 Access points:"
    echo "   - Web UI:       http://localhost:3000"
    echo "   - API Docs:     http://localhost:8000/docs"
    echo "   - Backend API:  http://localhost:8000"
    echo "   - Grafana:      http://localhost:3001 (admin/admin)"
    echo "   - Jaeger:       http://localhost:16686"
    echo ""
    echo "📚 Documentation:"
    echo "   - README:       ./README.md"
    echo "   - API Guide:    ./docs/API_GUIDE.md"
    echo "   - Audit Report: ./docs/DEEP_AUDIT_REPORT.md"
    echo ""
    echo "🛑 To stop: docker-compose down"
    echo "🔄 To restart: docker-compose restart"
else
    echo -e "${RED}❌ Some services failed to start. Check logs with: docker-compose logs${NC}"
    exit 1
fi
