# 🚀 100% Free Deployment Guide

This guide details how to deploy VoiceForge Universal Edition for $0 using industry-leading free tiers.

## 1. Oracle Cloud Free Tier (The "Gold Standard")
Oracle offers the most generous free tier, providing 4 ARM-based Ampere A1 Compute instances with 24GB of RAM. This is enough to run VoiceForge with full SOTA models.

### Steps:
1. **Sign up**: Create an account at [Oracle Cloud](https://www.oracle.com/cloud/free/).
2. **Create Instance**:
   - OS: Ubuntu 22.04 or Oracle Linux 8.
   - Processor: Ampere (ARM).
   - Memory: 24GB.
3. **Setup Docker**:
   ```bash
   sudo apt update && sudo apt install docker.io docker-compose -y
   ```
4. **Deploy**:
   ```bash
   git clone https://github.com/yourusername/voiceforge
   cd voiceforge
   docker-compose -f docker-compose.yml up -d
   ```

## 2. Hugging Face Spaces (Quick Demo)
Perfect for showcasing specific ML features like Legal Mode or Emotion Analysis.

### Steps:
1. Create a new **Space** on Hugging Face.
2. Select **Docker** as the SDK.
3. Choose the **Free CPU Tier** (or GPU if you have a grant).
4. Push your repository to the Space.
5. Hugging Face will automatically build and serve the `frontend/Dockerfile`.

## 3. Coolify (Self-Hosted PaaS)
If you have a VPS (like the Oracle one), use Coolify to manage your deployments with a Heroku-like interface.

1. Install Coolify on your VPS:
   ```bash
   curl -fsSL https://cdn.coollabs.io/coolify/install.sh | bash
   ```
2. Connect your GitHub repository.
3. Coolify will handle SSL, Auto-deploy on push, and database backups—all for free.

## 4. Vercel / Netlify (React Frontend)
The `frontend-v2` can be hosted for free on Vercel or Netlify.

1. Connect your repository.
2. Set the build command to `npm run build` and output directory to `dist`.
3. Configure your `API_BASE_URL` environment variable to point to your backend (hosted on Oracle).

---

*Note: VoiceForge is designed to be efficient. On a 24GB machine, you can run STT, TTS, and the Jarvis Agent concurrently with minimal swapping.*
