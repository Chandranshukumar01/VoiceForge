# VoiceForge Deployment Guide

Complete deployment instructions for VoiceForge v1.0.

---

## Table of Contents

1. [Quick Start (Docker)](#quick-start-docker)
2. [Local Development](#local-development)
3. [Free Cloud Deployment](#free-cloud-deployment)
4. [Production Deployment](#production-deployment)
5. [Troubleshooting](#troubleshooting)

---

## Quick Start (Docker)

The fastest way to get VoiceForge running locally.

### Prerequisites

- Docker Desktop 4.0+ (Windows/Mac) or Docker Engine 20.10+ (Linux)
- 8GB RAM minimum (16GB recommended)
- 10GB free disk space

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge
```

### Step 2: Start Services

```bash
# Using the provided script (recommended)
./start.sh        # Linux/Mac
.\start.bat       # Windows

# Or manually with Docker Compose
docker-compose up -d
```

### Step 3: Verify Installation

```bash
# Check all services are running
docker-compose ps

# Test API health
curl http://localhost:8000/health

# Access web interface
open http://localhost:3000  # Mac
start http://localhost:3000  # Windows
xdg-open http://localhost:3000  # Linux
```

### Default Ports

| Service | URL | Purpose |
|---------|-----|---------|
| Web UI | http://localhost:3000 | React Frontend |
| API | http://localhost:8000 | FastAPI Backend |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Grafana | http://localhost:3001 | Monitoring |
| Jaeger | http://localhost:16686 | Tracing |

---

## Local Development

For developers who want to modify the code.

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Create virtual environment
python -m venv venv

# 3. Activate environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate    # Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
# 1. Navigate to frontend
cd frontend-v2

# 2. Install dependencies
npm install

# 3. Start development server
npm start
```

### Environment Variables

Create a `.env` file in the project root:

```env
# Required
VOICEFORGE_SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://voiceforge:voiceforge@localhost:5432/voiceforge
REDIS_URL=redis://localhost:6379
VALKEY_URL=redis://localhost:6379

# Optional (with defaults)
POSTGRES_USER=voiceforge
POSTGRES_PASSWORD=voiceforge
POSTGRES_DB=voiceforge
LOG_LEVEL=INFO
```

Generate a secure secret key:
```bash
# Linux/Mac
openssl rand -hex 32

# Python
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## Free Cloud Deployment

Deploy VoiceForge for free on various cloud providers.

### Option 1: Oracle Cloud Free Tier

**Best for:** Permanent free hosting with generous resources

**Specs:**
- 4 ARM cores (24GB RAM)
- 200GB storage
- Always free

**Steps:**

1. Sign up at [cloud.oracle.com](https://cloud.oracle.com)
2. Create an Always Free ARM instance (Ubuntu 22.04)
3. Connect via SSH:
   ```bash
   ssh ubuntu@YOUR_INSTANCE_IP
   ```

4. Install Docker:
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo usermod -aG docker $USER
   newgrp docker
   ```

5. Clone and deploy:
   ```bash
   git clone https://github.com/yourusername/voiceforge.git
   cd voiceforge
   
   # Create .env file
   echo "VOICEFORGE_SECRET_KEY=$(openssl rand -hex 32)" > .env
   
   # Start services
   docker-compose up -d
   ```

6. Open firewall ports:
   - Go to Oracle Cloud Console → Networking → Security Lists
   - Add ingress rules for ports 80, 443, 8000, 3000

7. Set up domain (optional):
   ```bash
   # Install Caddy as reverse proxy
   sudo apt install -y debian-keyring debian-archive-keyring apt-transport-https
   curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
   curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
   sudo apt update
   sudo apt install caddy
   ```

   Create `/etc/caddy/Caddyfile`:
   ```
   your-domain.com {
       reverse_proxy localhost:3000
   }
   
   api.your-domain.com {
       reverse_proxy localhost:8000
   }
   ```

   ```bash
   sudo systemctl reload caddy
   ```

---

### Option 2: Hugging Face Spaces

**Best for:** Demo and sharing with the ML community

**Steps:**

1. Go to [huggingface.co/spaces](https://huggingface.co/spaces)
2. Click "Create new Space"
3. Select "Docker" as SDK
4. Clone the space:
   ```bash
   git clone https://huggingface.co/spaces/YOUR_USERNAME/voiceforge
   cd voiceforge
   ```

5. Add VoiceForge code:
   ```bash
   # Copy your VoiceForge code here
   cp -r /path/to/voiceforge/* .
   ```

6. Create `Dockerfile`:
   ```dockerfile
   FROM python:3.10-slim
   
   WORKDIR /app
   COPY . .
   
   RUN pip install -r requirements.txt
   
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
   ```

7. Push to deploy:
   ```bash
   git add .
   git commit -m "Initial deployment"
   git push
   ```

---

### Option 3: Render.com

**Best for:** Easy deployment with automatic HTTPS

**Steps:**

1. Sign up at [render.com](https://render.com)
2. Click "New" → "Web Service"
3. Connect your GitHub repo
4. Configure:
   - **Environment:** Docker
   - **Branch:** main
   - **Plan:** Free

5. Add environment variables in Render dashboard:
   - `VOICEFORGE_SECRET_KEY`
   - `DATABASE_URL`
   - `REDIS_URL`

6. Deploy! Render will automatically build and deploy.

---

### Option 4: Google Cloud Run

**Best for:** Serverless, pay-per-use scaling

**Steps:**

1. Install Google Cloud SDK:
   ```bash
   # Follow https://cloud.google.com/sdk/docs/install
   ```

2. Authenticate:
   ```bash
   gcloud auth login
   gcloud config set project YOUR_PROJECT_ID
   ```

3. Build and push container:
   ```bash
   # Backend
   cd backend
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/voiceforge-backend
   
   # Deploy
   gcloud run deploy voiceforge-backend \
     --image gcr.io/YOUR_PROJECT_ID/voiceforge-backend \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --memory 4Gi \
     --cpu 2
   ```

4. For PostgreSQL, use Cloud SQL:
   ```bash
   gcloud sql instances create voiceforge-db \
     --database-version POSTGRES_15 \
     --tier db-f1-micro \
     --region us-central1
   ```

---

## Production Deployment

For enterprise-grade production deployments.

### Kubernetes (Recommended for Scale)

```bash
# 1. Create cluster (using GKE example)
gcloud container clusters create voiceforge \
  --num-nodes=3 \
  --machine-type=n2-standard-4 \
  --region=us-central1

# 2. Get credentials
gcloud container clusters get-credentials voiceforge --region=us-central1

# 3. Deploy
kubectl apply -f deploy/k8s/namespace.yaml
kubectl apply -f deploy/k8s/configmap.yaml
kubectl apply -f deploy/k8s/secrets.yaml
kubectl apply -f deploy/k8s/postgres.yaml
kubectl apply -f deploy/k8s/redis.yaml
kubectl apply -f deploy/k8s/backend.yaml
kubectl apply -f deploy/k8s/frontend.yaml
kubectl apply -f deploy/k8s/ingress.yaml

# 4. Verify
kubectl get pods -n voiceforge
kubectl get svc -n voiceforge
```

### Multi-Region Deployment

For high availability across regions:

```bash
# Primary region
docker-compose -f deploy/multi-region/docker-compose.yml up -d

# Secondary region (replica)
docker-compose -f deploy/multi-region/docker-compose.yml \
  -e REGION=us-west-2 \
  -e ROLE=secondary \
  up -d
```

See `deploy/multi-region/` for full configuration.

---

## Environment Configuration

### Production Environment Variables

```env
# Required
VOICEFORGE_SECRET_KEY=<generate-strong-key>
DATABASE_URL=postgresql://user:pass@prod-db:5432/voiceforge
REDIS_URL=redis://prod-redis:6379
VALKEY_URL=redis://prod-redis:6379

# Security
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
JWT_SECRET_KEY=<different-from-secret-key>

# External Services (optional)
SENTRY_DSN=https://xxx@yyy.ingest.sentry.io/zzz
POSTHOG_API_KEY=phc_xxx

# Performance
WORKER_CONCURRENCY=4
MAX_UPLOAD_SIZE=524288000
CACHE_TTL=3600

# Feature Flags
ENABLE_ANALYTICS=true
ENABLE_RATE_LIMITING=true
```

### SSL/TLS Configuration

**Using Let's Encrypt with Caddy:**

```caddyfile
# /etc/caddy/Caddyfile
yourdomain.com {
    reverse_proxy localhost:3000
    encode gzip
    tls admin@yourdomain.com
}

api.yourdomain.com {
    reverse_proxy localhost:8000
    encode gzip
    tls admin@yourdomain.com
}
```

**Using Nginx:**

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
    }
}
```

---

## Monitoring & Logging

### Health Checks

VoiceForge includes built-in health checks:

```bash
# Check API health
curl http://localhost:8000/health

# Check with memory stats
curl http://localhost:8000/health/memory

# Check database connection
curl http://localhost:8000/health/db

# Check all dependencies
curl http://localhost:8000/health/all
```

### Prometheus Metrics

Metrics available at `http://localhost:8000/metrics`:

- `voiceforge_requests_total` - Total HTTP requests
- `voiceforge_request_duration_seconds` - Request latency
- `voiceforge_transcriptions_total` - Transcriptions processed
- `voiceforge_memory_usage_bytes` - Memory usage

### Grafana Dashboard

Default dashboard includes:
- Request rate and latency
- Error rates
- Model inference times
- Cache hit/miss rates
- Queue depth

Access at `http://localhost:3001` (admin/admin)

---

## Backup & Recovery

### Database Backup

```bash
# Automated daily backup (add to crontab)
0 2 * * * pg_dump $DATABASE_URL | gzip > /backups/voiceforge_$(date +%Y%m%d).sql.gz

# Manual backup
docker-compose exec postgres pg_dump -U voiceforge voiceforge > backup.sql

# Restore
docker-compose exec -T postgres psql -U voiceforge voiceforge < backup.sql
```

### File Storage Backup

```bash
# Sync uploads to S3
aws s3 sync /app/uploads s3://voiceforge-backups/uploads/

# Or use rclone for any cloud storage
rclone sync /app/uploads remote:voiceforge-backups
```

---

## Troubleshooting

### Common Issues

#### Issue: "Connection refused" on startup

**Cause:** Services not ready yet

**Solution:**
```bash
# Wait for all services
docker-compose up -d
sleep 30
docker-compose ps
```

#### Issue: Out of memory during transcription

**Cause:** Large audio files with high-quality models

**Solution:**
```bash
# Increase container memory
docker-compose up -d --memory=8g

# Or use smaller model
# In .env: WHISPER_MODEL=base
```

#### Issue: Slow transcription performance

**Cause:** Running on CPU instead of GPU

**Solution:**
```bash
# Enable GPU support (if available)
docker-compose -f docker-compose.yml -f docker-compose.gpu.yml up -d
```

#### Issue: Database connection errors

**Cause:** PostgreSQL not ready or wrong credentials

**Solution:**
```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Reset database (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d
```

#### Issue: Frontend build fails

**Cause:** Node modules missing or outdated

**Solution:**
```bash
cd frontend-v2
rm -rf node_modules package-lock.json
npm install
npm start
```

### Debug Mode

Enable detailed logging:

```bash
# Backend debug mode
LOG_LEVEL=DEBUG uvicorn app.main:app --reload

# Docker debug
docker-compose logs -f backend
```

### Support Resources

- **Documentation:** [Full Docs](./INDEX.md)
- **Issues:** [GitHub Issues](https://github.com/yourusername/voiceforge/issues)
- **Discussions:** [GitHub Discussions](https://github.com/yourusername/voiceforge/discussions)

---

## Performance Tuning

### For High Traffic

1. **Increase worker processes:**
   ```env
   WORKERS=4
   ```

2. **Enable database connection pooling:**
   ```env
   DB_POOL_SIZE=20
   DB_MAX_OVERFLOW=30
   ```

3. **Use Redis for caching:**
   ```env
   CACHE_BACKEND=redis
   CACHE_TTL=7200
   ```

4. **Enable CDN for static files:**
   ```env
   STATIC_CDN_URL=https://cdn.yourdomain.com
   ```

### For Low Memory

1. **Use smaller models:**
   ```env
   WHISPER_MODEL=small
   TTS_MODEL=light
   ```

2. **Reduce cache size:**
   ```env
   CACHE_MAX_SIZE=100
   ```

3. **Enable model unloading:**
   ```env
   MODEL_IDLE_TIMEOUT=300
   ```

---

*Last Updated: February 2026 | Deployment Guide v1.0*
