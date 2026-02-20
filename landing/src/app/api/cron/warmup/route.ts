import { NextResponse } from 'next/server';
import { waitUntil } from '@vercel/functions';

export const runtime = 'nodejs';
export const maxDuration = 300;

export async function GET(request: Request) {
  const authHeader = request.headers.get('authorization');
  if (authHeader !== `Bearer ${process.env.CRON_SECRET}`) {
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
  }

  waitUntil(warmupAllTiers());
  
  return NextResponse.json({ 
    status: 'background-warmup-started',
    timestamp: new Date().toISOString(),
  });
}

async function warmupAllTiers() {
  await fetch('https://huggingface.co/spaces/Chandranshukumar01/VoiceForge');
  await fetch('https://api.github.com/repos/Chandranshukumar01/VoiceForge', {
    headers: { Authorization: `token ${process.env.GITHUB_TOKEN}` },
  });
  
  const { kv } = await import('@vercel/kv');
  await kv.set('warmup:last-run', Date.now());
}
