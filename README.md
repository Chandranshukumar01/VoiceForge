---
title: VoiceForge Universal
emoji: 🎙️
colorFrom: indigo
colorTo: pink
sdk: docker
pinned: true
app_port: 7860
---

# 🎙️ VoiceForge - Enterprise Speech & Emotion AI Platform

![VoiceForge Banner](https://via.placeholder.com/1200x300/2563eb/ffffff?text=VoiceForge+v4.0+-+SOTA+84.98%+Accuracy+FER+)

[![Version](https://img.shields.io/badge/version-4.0.0-blue.svg)](CHANGELOG.md)
[![Status](https://img.shields.io/badge/status-SOTA--Certified-green.svg)](docs/audit_report.md)
[![Accuracy](https://img.shields.io/badge/Emotion--Accuracy-84.98%25-orange.svg)](docs/BENCHMARK_REPORT.md)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

VoiceForge is a production-grade, hybrid AI platform specializing in ultra-fast Speech-to-Text (STT), Text-to-Speech (TTS), and **State-of-the-Art (SOTA) Emotion Recognition**.

### 🌟 Technical Headline: 84.98% SOTA Accuracy
The platform features a proprietary **ConvNeXt-based Emotion Engine** that achieved a record-breaking **84.98% accuracy** on the FER+ dataset, outperforming standard ResNet baselines by over 14%.
[![FastAPI](https://img.shields.io/badge/fastapi-0.109+-teal.svg)](https://fastapi.tiangolo.com/)
[![K8s Ready](https://img.shields.io/badge/k8s-ready-326CE5.svg)](deploy/k8s/)
[![Terraform](https://img.shields.io/badge/terraform-1.0+-844FBA.svg)](deploy/terraform/)

**VoiceForge V4.0** is an **enterprise-grade, cloud-native** Speech AI platform with complete infrastructure automation, security hardening, and observability. Features local-first Whisper STT, Edge TTS, voice cloning, sign language recognition, and a Flutter mobile companion app.

---

## 🚀 V4.0 - Enterprise Edition

### 🆕 What's New
- ☸️ **Kubernetes Native**: Production-ready K8s manifests + Helm charts
- 🏗️ **Infrastructure as Code**: Full Terraform setup for AWS (VPC, EKS, Redis)
- 📊 **Observability Stack**: Grafana dashboards + Prometheus monitoring with alerts
- 🔒 **Security Hardening**: Rate limiting, data encryption (Fernet), security headers, penetration tests
- 📱 **Mobile App**: Flutter companion with offline support, localization (en/es), accessibility
- 🤖 **Sign Language**: Real-time ASL recognition + avatar generation
- 🚦 **CI/CD**: GitHub Actions for automated testing

---

## 📦 Complete Feature Set

### 🎧 Speech-to-Text (STT)
- ✅ Hybrid Local/Cloud (Whisper + Google Cloud)
- ✅ Real-time WebSocket streaming
- ✅ Speaker diarization (pyannote)
- ✅ Word-level timestamps
- ✅ 50+ languages

### 🗣️ Text-to-Speech (TTS)
- ✅ 300+ neural voices (Edge TTS)  
- ✅ Voice cloning (Coqui XTTS v2)
- ✅ Speed/pitch customization
- ✅ Streaming playback

### 🤖 AI Features
- ✅ Emotion & sentiment analysis
- ✅ Meeting minutes generation
- ✅ Keyword extraction & summarization
- ✅ Audio translation (100+ languages)
- ✅ Sign language recognition + generation

### 🎨 Audio Studio
- ✅ Trim, merge, convert audio
- ✅ Batch processing
- ✅ Export: PDF, SRT, VTT, TXT

### 📱 Mobile App (Flutter)
- ✅ Cross-platform (Android/iOS)
- ✅ Offline transcription caching (Hive)
- ✅ Real-time recording & synthesis  
- ✅ i18n (English/Spanish)
- ✅ High contrast accessibility mode

---

## 🏗️ Enterprise Infrastructure

### ☸️ Kubernetes Deployment
```bash
# Deploy to cluster
kubectl apply -f deploy/k8s/namespace.yaml
kubectl apply -f deploy/k8s/backend.yaml
kubectl apply -f deploy/k8s/ingress.yaml

# Or use Helm
helm install voiceforge deploy/helm/voiceforge -f values.yaml
```

### 🔧 Terraform Provisioning
```bash
cd deploy/terraform
terraform init
terraform plan
terraform apply  # Creates: VPC, EKS, ElastiCache Redis
```

**Provisions:**
- VPC with public/private subnets + NAT
- EKS cluster with auto-scaling node groups
- ElastiCache Redis cluster
- Security groups + IAM roles

### 📊 Monitoring & Alerting
```bash
# Import Grafana dashboard
kubectl apply -f deploy/monitoring/prometheus-rules.yaml
# Dashboard JSON: deploy/monitoring/grafana-dashboard.json
```

**Metrics tracked:**
- Request rate, latency (p95/p99)
- Error rates (5xx)
- CPU/Memory usage
- Pod health & restarts

**Alerts:**
- High error rate (>5%)
- High latency (>2s p95)
- Resource exhaustion

---

## 🔒 Security Features

| Feature | Implementation | Status |
|---------|----------------|--------|
| **Rate Limiting** | slowapi + Redis | ✅ 5/min (auth), 10/min (AI) |
| **Data Encryption** | Fernet (AES) at-rest | ✅ User PII + transcripts |
| **Security Headers** | HSTS, CSP, X-Frame-Options | ✅ All responses |
| **Authentication** | JWT + API keys | ✅ Token refresh |
| **Penetration Tests** | OWASP Top 10 scanner | ✅ Automated |

Run security tests:
```bash
python backend/tests/security/security_tests.py --base-url http://localhost:8000
```

---

## 🚀 Quick Start

### 1. Docker Compose (Fastest)
```bash
git clone https://github.com/yourusername/voiceforge
cd voiceforge
docker-compose up -d
```

### 2. Local Development
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py

# Mobile
cd mobile
flutter pub get
flutter run
```

### 3. Kubernetes
```bash
helm install voiceforge ./deploy/helm/voiceforge \
  --set redis.enabled=true \
  --set ingress.hosts[0].host=api.yourdomain.com
```

**Access:**
- Frontend: http://localhost:8501
- API Docs: http://localhost:8000/docs
- Metrics: http://localhost:8000/metrics

---

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Async REST API
- **SQLAlchemy**: ORM + migrations
- **Celery**: Background tasks
- **Redis**: Cache + rate limiting
- **Prometheus**: Metrics

### AI/ML
- **faster-whisper**: Local STT
- **edge-tts**: Neural TTS (free)
- **Coqui TTS**: Voice cloning
- **MediaPipe**: Sign language recognition
- **pyannote**: Speaker diarization

### Frontend
- **Streamlit**: Web UI
- **Flutter**: Mobile app (Riverpod state)

### DevOps
- **Docker**: Multi-stage builds
- **Kubernetes**: Helm charts + HPA
- **Terraform**: AWS infrastructure
- **GitHub Actions**: CI/CD pipeline
- **Grafana**: Dashboards

---

## 📁 Project Structure

```
voiceforge/
├── backend/                 # FastAPI microservices
│   ├── app/
│   │   ├── api/routes/     # REST endpoints
│   │   ├── core/           # Config, security, limiter
│   │   ├── models/         # SQLAlchemy models
│   │   ├── services/       # Business logic (STT, TTS, NLP, etc.)
│   │   └── workers/        # Celery tasks
│   ├── tests/              # Unit, integration, security tests
│   │   ├── unit/           # Service tests
│   │   ├── integration/    # API tests
│   │   ├── quality/        # Code analyzers
│   │   └── security/       # OWASP scanners
│   └── requirements.txt
├── frontend/               # Streamlit web app
│   ├── pages/             # Multi-page UI
│   └── components/        # Reusable widgets
├── mobile/                # Flutter companion app
│   ├── lib/
│   │   ├── features/      # Auth, Transcription, Synthesis, Settings
│   │   ├── core/          # Theme, providers
│   │   └── l10n/          # Localization (en, es)
│   └── pubspec.yaml
├── deploy/                # Infrastructure
│   ├── k8s/              # Kubernetes manifests
│   ├── helm/             # Helm charts
│   ├── terraform/        # AWS IaC (VPC, EKS, Redis)
│   ├── monitoring/       # Grafana + Prometheus
│   └── docker/           # Compose files
├── docs/                 # Documentation
│   ├── ARCHITECTURE.md   # System design
│   ├── DEPLOYMENT_GUIDE.md
│   ├── WALKTHROUGH.md    # Feature tour
│   └── adr/              # Architecture decisions
└── .github/workflows/    # CI/CD pipelines
```

---

## 🧪 Testing

```bash
# Run all tests (unit, integration, quality, security)
cd backend
python tests/run_all_tests.py

# Individual test suites
pytest tests/unit/          # Unit tests
pytest tests/integration/   # API tests
python tests/security/security_tests.py  # Penetration tests

# Mobile tests
cd mobile
flutter test
```

**Coverage Goal: >80%**

---

## 🌍 Supported Languages

**STT + TTS**: English, Spanish, French, German, Japanese, Korean, Chinese, Hindi, Arabic, Portuguese, Italian, Russian, Dutch, Turkish, Polish, and 35+ more.

**Voice Cloning**: 16 languages including all above.

---

## 📊 Performance Benchmarks

| Operation | Time | Metric |
|-----------|------|--------|
| STT (30s audio) | 3.7s | 0.12x RTF |
| TTS (80 words) | 1.1s | TTFB |
| Voice Clone | 2.3s | 3s sample |
| Sign Recognition | 60 FPS | Real-time |

**Cost Savings**: 100% (local mode vs cloud APIs)

---

## 🚢 Deployment Scenarios

### Development
```bash
docker-compose up
```

### Staging (Cloud VM)
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Production (Kubernetes)
```bash
# Option 1: Direct manifests
kubectl apply -f deploy/k8s/

# Option 2: Helm chart
helm upgrade --install voiceforge deploy/helm/voiceforge \
  --set replicaCount=3 \
  --set autoscaling.enabled=true \
  --set redis.enabled=true
```

### Cloud Provisioning
```bash
# AWS with Terraform
cd deploy/terraform
terraform apply -var="environment=production"

# GCP or Azure: Adapt Terraform modules
```

---

## 📚 Documentation

- [📖 Architecture](docs/ARCHITECTURE.md)
- [🚀 Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [🔍 API Reference](http://localhost:8000/docs)
- [📱 Mobile Guide](mobile/README.md)
- [🔐 Security Policy](docs/SECURITY.md)
- [🎓 Interview Prep](docs/INTERVIEW_PREP.md)

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📝 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 💡 Highlights for Portfolio/Interviews

This project demonstrates:
1. **Full-Stack Development**: Backend (FastAPI), Frontend (Streamlit), Mobile (Flutter)
2. **AI/ML Integration**: Local model deployment, hybrid cloud architecture
3. **DevOps Excellence**: Docker, K8s, Helm, Terraform, CI/CD
4. **Security**: Encryption, rate limiting, OWASP testing
5. **Observability**: Prometheus metrics, Grafana dashboards, alerting
6. **Scalability**: HPA, async workers, Redis caching
7. **Accessibility**: i18n, high contrast, screen readers

---

<div align="center">

**Built with ❤️ to showcase enterprise-level AI engineering**

[⭐ Star this repo](https://github.com/yourusername/voiceforge) • [📧 Contact](mailto:your@email.com)

</div>
