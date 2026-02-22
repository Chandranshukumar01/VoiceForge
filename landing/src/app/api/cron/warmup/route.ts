export const dynamic = 'force-dynamic';

import { NextResponse } from 'next/server';
import { waitUntil } from '@vercel/functions';
import { redis } from '@/lib/redis';
import { validateAuthHeader } from '@/lib/validation';
import { logger } from '@/lib/logger';
import { mergeCors } from '@/lib/cors';

export async function GET(request: Request) {
  // Validate authorization header format and value
  const authHeader = request.headers.get('authorization');

  if (!validateAuthHeader(authHeader)) {
    logger.warn('Invalid auth header format', { route: '/api/cron/warmup' });
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401, headers: mergeCors() });
  }

  const expectedToken = process.env.CRON_SECRET;
  if (!expectedToken) {
    logger.error('CRON_SECRET not configured', undefined, { route: '/api/cron/warmup' });
    return NextResponse.json({ error: 'Server configuration error' }, { status: 500, headers: mergeCors() });
  }

  const token = authHeader?.replace('Bearer ', '');
  if (token !== expectedToken) {
    logger.warn('Invalid cron secret', { route: '/api/cron/warmup' });
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401, headers: mergeCors() });
  }

  waitUntil(warmupAllTiers());

  return NextResponse.json(
    {
      status: 'background-warmup-started',
      timestamp: new Date().toISOString(),
    },
    { headers: mergeCors() }
  );
}

export function OPTIONS() {
  return new NextResponse(null, {
    status: 204,
    headers: mergeCors(),
  });
}

async function warmupAllTiers() {
  await fetch('https://huggingface.co/spaces/Chandranshukumar01/VoiceForge');
  await fetch('https://api.github.com/repos/Chandranshukumar01/VoiceForge', {
    headers: { Authorization: `Bearer ${process.env.GITHUB_TOKEN}` },
  });
  if (redis) await redis.set('warmup:last-run', Date.now());
}
