# VoiceForge Deployment Guide

## Quick Start (Docker)

```bash
# Clone repository
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge

# Start all services
docker-compose up -d

# Access
# API: http://localhost:8000
# UI: http://localhost:8501
# Metrics: http://localhost:3000
```

## Free Cloud Deployment Options

### Option 1: Oracle Cloud Free Tier (Recommended)
- **Specs:** 4 vCPU, 24GB RAM, 200GB storage
- **Cost:** $0 forever
- **Performance:** Full GPU support (ARM)

```bash
# 1. Create instance (Ubuntu 22.04)
# 2. Install Docker
curl -fsSL https://get.docker.com | sh

# 3. Clone and deploy
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge
docker-compose -f docker-compose.oracle.yml up -d
```

### Option 2: Hugging Face Spaces
- **Best for:** Demos, sharing
- **Limitations:** 16GB RAM, CPU only
- **URL:** `https://huggingface.co/spaces/yourname/voiceforge` 

### Option 3: Render Free Tier
- **Specs:** 512MB RAM (sleeps after 15min)
- **Best for:** Development, testing
- **One-click deploy:** [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

## Production Checklist

- [ ] Change default passwords
- [ ] Enable HTTPS (Let's Encrypt)
- [ ] Configure backups (PostgreSQL)
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure log rotation
- [ ] Enable firewall (ufw/cloud security groups)

## Environment Variables

```bash
# Required
DATABASE_URL=postgresql://user:pass@localhost/voiceforge
VALKEY_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here

# Optional
MODEL_PROFILE=high_end_gpu  # or cpu_optimized, edge
ENABLE_GPU=true
LOG_LEVEL=INFO
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Out of memory | Use `MODEL_PROFILE=cpu_optimized` |
| Slow STT | Enable GPU or use `whisper-medium` |
| Database errors | Run `docker-compose exec postgres psql -U postgres` |
