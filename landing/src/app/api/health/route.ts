export const dynamic = 'force-dynamic';

import { NextResponse } from 'next/server';
import { waitUntil } from '@vercel/functions';
import { redis } from '@/lib/redis';
import { logger } from '@/lib/logger';
import { checkRateLimit, getClientIP } from '@/lib/ratelimit';
import { mergeCors } from '@/lib/cors';

// Fluid Compute: Up to 300s execution
export const maxDuration = 300;

export async function GET(request: Request) {
  const start = Date.now();

  // Rate limiting (more lenient for health checks)
  const clientIP = getClientIP(request);
  const rateLimitResult = await checkRateLimit(`health:${clientIP}`);

  if (!rateLimitResult.success) {
    return NextResponse.json(
      { error: 'Too many requests', retryAfter: rateLimitResult.reset },
      {
        status: 429,
        headers: mergeCors({
          'Retry-After': String(Math.ceil((rateLimitResult.reset - Date.now()) / 1000)),
        }),
      }
    );
  }

  // Check cache first (only when Redis is configured)
  if (redis) {
    const cached = await redis.get('health:status');
    if (cached && typeof cached === 'object' && cached !== null && 'timestamp' in cached && Date.now() - (cached as { timestamp: number }).timestamp < 60000) {
      return NextResponse.json(cached, { headers: mergeCors({ 'x-cache': 'HIT' }) });
    }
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

  // Cache result (only when Redis is configured)
  if (redis) await redis.set('health:status', result, { ex: 60 });

  // BACKGROUND: Log analytics
  waitUntil(logAnalytics(result));

  // BACKGROUND: Warm up if cold
  if (hfStatus.status === 'cold') {
    waitUntil(warmupHFSpace());
  }

  return NextResponse.json(result, {
    headers: mergeCors({
      'x-cache': 'MISS',
      'x-response-time': `${Date.now() - start}ms`,
      'X-RateLimit-Limit': String(rateLimitResult.limit),
      'X-RateLimit-Remaining': String(rateLimitResult.remaining),
      'X-RateLimit-Reset': String(rateLimitResult.reset),
    }),
  });
}

export function OPTIONS() {
  return new NextResponse(null, {
    status: 204,
    headers: mergeCors(),
  });
}

interface HealthAnalyticsData {
  status: string;
  timestamp: number;
  latency: number;
  services: Record<string, unknown>;
}

async function logAnalytics(data: HealthAnalyticsData): Promise<void> {
  // Analytics data logged in production environment
  // Consider using proper analytics service (e.g., Vercel Analytics, Datadog)
  if (process.env.NODE_ENV === 'production') {
    logger.info('Health check', { latency: data.latency, status: data.status, route: '/api/health' });
  }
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
      headers: { Authorization: `Bearer ${process.env.GITHUB_TOKEN}` },
      signal: AbortSignal.timeout(5000),
    });
    return { status: res.ok ? 'online' : 'error' };
  } catch (e) {
    return { status: 'offline', error: (e as Error).message };
  }
}
