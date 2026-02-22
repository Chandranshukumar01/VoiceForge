# VoiceForge Landing Page

> **Universal Communication Platform** with 3-tier AI architecture - Next.js 16, React 19, Vercel Fluid Compute

[![Next.js 16](https://img.shields.io/badge/Next.js-16-black?style=flat-square&logo=next.js)](https://nextjs.org/)
[![React 19](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react)](https://react.dev/)
[![Vercel](https://img.shields.io/badge/Vercel-Deployed-000000?style=flat-square&logo=vercel)](https://voiceforge.vercel.app)
[![Tests](https://img.shields.io/badge/Tests-209%20passing-brightgreen?style=flat-square)](https://github.com/Chandranshukumar01/VoiceForge)

## Tech Stack

- **Next.js 16** - Turbopack default, React Compiler, Cache Components
- **React 19** - Server Components, Actions API, View Transitions
- **Vercel Edge** - proxy.ts routing, geo-detection, tier optimization
- **Fluid Compute** - 300s background tasks, waitUntil API
- **Vercel KV** - Global cache, analytics, session management
- **Vercel Blob** - Private asset storage

## Project Structure

```
landing/
├── src/
│   ├── app/                    # Next.js 16 App Router
│   │   ├── api/               # Fluid Compute API routes
│   │   │   ├── cron/warmup/   # Background warmup jobs
│   │   │   └── health/        # Health check with KV cache
│   │   ├── layout.tsx         # Root layout with SEO
│   │   └── page.tsx           # Landing page
│   ├── lib/
│   │   ├── kv.ts              # Vercel KV operations
│   │   └── blob.ts            # Vercel Blob storage
│   └── components/            # React components
├── proxy.ts                   # Next.js 16 edge routing
├── next.config.ts             # Turbopack, React Compiler
├── vercel.json                # Cron jobs, headers, rewrites
└── package.json               # Next.js 16, React 19
```

## Features

### Next.js 16 Cutting-Edge
- **Turbopack** - 2-5x faster builds (default in v16)
- **React Compiler** - Auto-memoization, no useMemo needed
- **Cache Components** - Explicit `"use cache"` directive
- **proxy.ts** - Replaces middleware.ts for edge routing

### Vercel 2025 Platform
- **Fluid Compute** - 300s timeout for background tasks
- **Edge Network** - 130+ locations, <50ms latency
- **Vercel KV** - Global state, analytics, caching
- **Vercel Blob** - Private storage with auth

### VoiceForge Integration
- **3-Tier Detection** - LARGE/SMALL/LITE based on device
- **HF Space Demo** - Live CPU demo link
- **Real-time Metrics** - STT: 0.73s, TTS: 4.54s
- **209 Tests Passing** - Badge verification

## Development

```bash
# Install dependencies
npm install

# Development server (Turbopack enabled by default)
npm run dev

# Build for production
npm run build

# Deploy to Vercel
vercel --prod
```

## Environment Variables

Create `.env.local`:

```bash
# GitHub API (for repo stats)
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx

# Vercel KV (global cache) - required for rate limiting and API cache
KV_REST_API_URL=https://...
KV_REST_API_TOKEN=xxxxxxxx

# Vercel Blob (private storage)
BLOB_READ_WRITE_TOKEN=vercel_blob_xxxxxxxx

# Cron secret (for warmup jobs)
CRON_SECRET=your-secret-key

# Optional: CORS allowed origin (defaults to https://voiceforge.vercel.app)
# ALLOWED_ORIGIN=https://your-domain.com
```

Copy `.env.example` to `.env.local` and fill in values.

## Architecture

```
User → Vercel Edge Network
  ├── proxy.ts (Tier Detection)
  │   └── Device capability analysis
  ├── Next.js 16 App Router
  │   ├── React Server Components
  │   ├── Cache Components ("use cache")
  │   └── React Compiler (Auto-memo)
  └── Fluid Compute
      ├── Background warmup
      └── Analytics (waitUntil)
```

## Deployment

### Option 1: Vercel CLI
```bash
vercel --prod
```

### Option 2: GitHub Integration
1. Push to GitHub
2. Import to [vercel.com](https://vercel.com)
3. Configure environment variables
4. Auto-deploy on push

## Links

- **Live Demo**: [voiceforge.vercel.app](https://voiceforge.vercel.app)
- **HF Space**: [huggingface.co/spaces/Chandranshukumar01/VoiceForge](https://huggingface.co/spaces/Chandranshukumar01/VoiceForge)
- **GitHub**: [github.com/Chandranshukumar01/VoiceForge](https://github.com/Chandranshukumar01/VoiceForge)

## License

MIT - Open source, free to use

---

Built with Next.js 16, React 19, and Vercel 2025 platform
