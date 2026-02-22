# VoiceForge Deployment Guide

VoiceForge automatically adapts to your hardware with **three deployment tiers**:

| Tier | RAM | GPU | Features | Use Case |
|------|-----|-----|----------|----------|
| **Large** | 16GB+ | ✅ Required | Full features (Agent, Emotion, Sign) | Local with GPU |
| **Small** | 8-16GB | ❌ CPU only | TTS + Basic STT | Demo/HF Spaces |
| **Lite** | <8GB | ❌ CPU only | TTS + Tiny STT | Mobile/Low-end |

Auto-detection happens at startup, or set manually with `VOICEFORGE_TIER=large|small|lite`

## Quick Start (Docker - Large Tier)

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

### Option 1: Hugging Face Spaces (Small Tier - Demo)
**Best for:** Demos, sharing, no credit card required
**Specs:** 16GB RAM, CPU only (no GPU)
**Features:** TTS (Kokoro) + STT (Distil-Whisper) only
**Limitations:** Voice Agent, Emotion Recognition, Sign Language disabled

**Deploy:**
1. Go to [huggingface.co/spaces](https://huggingface.co/spaces)
2. Create new Space → Docker → from GitHub
3. Link: `Chandranshukumar01/VoiceForge`
4. Path: `hf_space/`
5. Or use our pre-built demo: [VoiceForge Demo](https://huggingface.co/spaces/Chandranshukumar01/VoiceForge)

**⚠️ Important:** This is a limited demo. For full features, install locally.

### Option 2: Oracle Cloud Free Tier (Small Tier - No GPU)
**Specs:** 4 vCPU, 24GB RAM, 200GB storage
**Cost:** $0 forever
**GPU:** ❌ CPU only (GPU deleted after 30-day trial)
**Performance:** ~10x slower than GPU for STT
**Requirements:** Credit card required for signup

**Catches:**
- "Out of Capacity" errors common (try multiple times)
- CPU-only Whisper = 1x RTF (vs 216x with GPU)
- No guaranteed availability

### Option 3: Self-Host at Home (Any Tier)
**Best for:** Full control, no cloud limits
**Requirements:** Your own computer, 16GB+ RAM preferred
**Cost:** $0

```bash
# Run locally
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Expose to internet (free)
npx ngrok http 8000
```

## Production Checklist

- [ ] Change default passwords
- [ ] Enable HTTPS (Let's Encrypt)
- [ ] Configure backups (PostgreSQL)
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure log rotation
- [ ] Enable firewall (ufw/cloud security groups)

## Environment Variables

```bash
# Tier selection (overrides auto-detection)
VOICEFORGE_TIER=large        # Options: large, small, lite

# Required
DATABASE_URL=postgresql://user:pass@localhost/voiceforge
VALKEY_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here

# Optional
MODEL_PROFILE=high_end_gpu   # Legacy, use VOICEFORGE_TIER instead
ENABLE_GPU=true
LOG_LEVEL=INFO
```

## Tier Details

### Large Tier (Full Production)
- Whisper Large v3 Turbo (10GB)
- Kokoro TTS
- Real-time Emotion Recognition
- Sign Language Translation
- Voice Cloning (XTTS)
- Jarvis Voice Agent (Llama 3.2 + Pipecat)
- 10 concurrent requests

### Small Tier (Demo/HF Spaces)
- Distil-Whisper Large v3 (2.5GB) - English optimized
- Kokoro TTS
- Basic Emotion (slow on CPU)
- No Voice Agent/Cloning/Sign Language
- 2 concurrent requests

### Lite Tier (Mobile/Low-end)
- Whisper Tiny (0.5GB) - Fastest
- Kokoro TTS
- No advanced features
- 1 concurrent request

## Windows Setup (Development)

For Windows development with GPU support:

```powershell
# 1. Prerequisites
# - Python 3.12 installed
# - NVIDIA GPU with drivers (GTX 1060 or better)
# - Git for Windows

# 2. Clone and setup
git clone https://github.com/yourusername/voiceforge.git
cd voiceforge\backend

# 3. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 4. Install PyTorch with CUDA 12.4
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124

# 5. Install other dependencies
pip install -r requirements.txt

# 6. Download ffmpeg (required for audio processing)
# Download from: https://www.gyan.dev/ffmpeg/builds/
# Extract to: C:\ffmpeg
# Add to PATH: C:\ffmpeg\bin

# 7. Install Ollama (for Voice Agent)
# Download from: https://ollama.com/download/windows
# Or use: winget install Ollama.Ollama

# 8. Set environment variables
$env:VOICEFORGE_SECRET_KEY="your-secure-key-here"
$env:DATABASE_URL="sqlite:///./voiceforge.db"
$env:DEBUG="true"

# 9. Start Ollama service
ollama serve
# In another terminal: ollama pull llama3.2:3b

# 10. Start VoiceForge backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Windows-Specific Requirements

| Component | Version | Download |
|-----------|---------|----------|
| Python | 3.12 | python.org |
| CUDA | 12.4 | NVIDIA website |
| ffmpeg | 8.0+ | gyan.dev |
| Ollama | Latest | ollama.com |

### Troubleshooting Windows

| Issue | Solution |
|-------|----------|
| `torch.cuda.is_available() = False` | Reinstall PyTorch with CUDA wheels |
| `ffmpeg not found` | Add `C:\ffmpeg\bin` to PATH |
| `nvidia-smi not recognized` | Install NVIDIA drivers |
| Ollama connection refused | Start with `ollama serve` |
