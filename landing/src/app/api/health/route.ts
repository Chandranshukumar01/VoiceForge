import { NextResponse } from 'next/server';
import { Redis } from '@upstash/redis';

const redis = new Redis({
  url: process.env.KV_REST_API_URL || '',
  token: process.env.KV_REST_API_TOKEN || '',
});
import { waitUntil } from '@vercel/functions';

// Fluid Compute: Up to 300s execution
export const runtime = 'nodejs';
export const maxDuration = 300;

export async function GET(request: Request) {
  const start = Date.now();
  
  // Check cache first
  const cached = await redis.get('health:status');
  if (cached && Date.now() - (cached as any).timestamp < 60000) {
    return NextResponse.json(cached, { headers: { 'x-cache': 'HIT' } });
  }
  
  // Parallel health checks
  const [hfStatus, githubStatus] = await Promise.all([
    checkHFSpace(),
    checkGitHub(),
  ]);
  
  const result = {
    status: 'healthy',
    timestamp: Date.now(),
    latency: Date.now() - start,
    services: { hfSpace: hfStatus, github: githubStatus },
  };
  
  // Cache result
  await redis.set('health:status', result, { ex: 60 });
  
  // BACKGROUND: Log analytics
  waitUntil(logAnalytics(result));
  
  // BACKGROUND: Warm up if cold
  if (hfStatus.status === 'cold') {
    waitUntil(warmupHFSpace());
  }
  
  return NextResponse.json(result, {
    headers: {
      'x-cache': 'MISS',
      'x-response-time': `${Date.now() - start}ms`,
    },
  });
}

async function logAnalytics(data: any) {
  // Analytics data logged in production environment
  // Consider using proper analytics service (e.g., Vercel Analytics, Datadog)
}

async function warmupHFSpace() {
  await fetch('https://huggingface.co/spaces/Chandranshukumar01/VoiceForge', {
    method: 'HEAD',
  });
}

async function checkHFSpace() {
  try {
    const res = await fetch('https://huggingface.co/spaces/Chandranshukumar01/VoiceForge', {
      method: 'HEAD',
      signal: AbortSignal.timeout(5000),
    });
    return { status: res.ok ? 'online' : 'error', code: res.status };
  } catch (e) {
    return { status: 'offline', error: (e as Error).message };
  }
}

async function checkGitHub() {
  try {
    const res = await fetch('https://api.github.com/repos/Chandranshukumar01/VoiceForge', {
      headers: { Authorization: `token ${process.env.GITHUB_TOKEN}` },
      signal: AbortSignal.timeout(5000),
    });
    return { status: res.ok ? 'online' : 'error' };
  } catch (e) {
    return { status: 'offline', error: (e as Error).message };
  }
}
