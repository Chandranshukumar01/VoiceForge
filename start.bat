@echo off
:: VoiceForge Universal - Quick Start Script for Windows
:: This script sets up and starts the entire VoiceForge platform

echo 🎙️  VoiceForge Universal v4.0 - Quick Start
echo ==============================================

:: Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

:: Check if .env file exists
if not exist .env (
    echo ⚠️  .env file not found. Creating from template...
    (
        echo # VoiceForge Environment Configuration
        echo VOICEFORGE_SECRET_KEY=CHANGE_ME_IN_PRODUCTION
        echo DATABASE_URL=postgresql://voiceforge:voiceforge@postgres:5432/voiceforge
        echo REDIS_URL=redis://valkey:6379
        echo VALKEY_URL=redis://valkey:6379
        echo POSTGRES_USER=voiceforge
        echo POSTGRES_PASSWORD=voiceforge
        echo POSTGRES_DB=voiceforge
    ) > .env
    echo ✅ Created .env file
)

:: Create necessary directories
echo 📁 Creating directories...
if not exist data\postgres mkdir data\postgres
if not exist data\redis mkdir data\redis
if not exist data\valkey mkdir data\valkey
if not exist data\models mkdir data\models
if not exist uploads mkdir uploads
if not exist exports mkdir exports
echo ✅ Directories created

:: Pull latest images
echo 🐳 Pulling Docker images...
docker-compose pull

:: Start services
echo 🚀 Starting VoiceForge services...
docker-compose up -d

:: Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 15 /nobreak >nul

:: Check if services are running
docker-compose ps | find "Up" >nul
if errorlevel 1 (
    echo ❌ Some services failed to start. Check logs with: docker-compose logs
    exit /b 1
)

echo.
echo ✅ VoiceForge is now running!
echo.
echo 📍 Access points:
echo    - Web UI:       http://localhost:3000
echo    - API Docs:     http://localhost:8000/docs
echo    - Backend API:  http://localhost:8000
echo    - Grafana:      http://localhost:3001 (admin/admin)
echo    - Jaeger:       http://localhost:16686
echo.
echo 📚 Documentation:
echo    - README:       .\README.md
echo    - API Guide:    .\docs\API_GUIDE.md
echo    - Audit Report: .\docs\DEEP_AUDIT_REPORT.md
echo.
echo 🛑 To stop: docker-compose down
echo 🔄 To restart: docker-compose restart
echo.
pause
