import { redis } from '@/lib/redis';

// VoiceForge-specific KV operations with typed interfaces
export interface DemoStatus {
  hfSpace: 'online' | 'offline' | 'degraded';
  github: 'online' | 'offline';
  lastChecked: number;
  responseTime: number;
}

export interface VoiceForgeMetrics {
  sttLatency: number;
  ttsLatency: number;
  testsPassing: number;
  timestamp: number;
}

// Cache demo status for 5 minutes
export async function getCachedDemoStatus(): Promise<DemoStatus | null> {
  if (!redis) return null;
  return redis.get<DemoStatus>('voiceforge:demo:status');
}

export async function setCachedDemoStatus(status: DemoStatus): Promise<void> {
  if (!redis) return;
  await redis.set('voiceforge:demo:status', status, { ex: 300 }); // 5 min TTL
}

// Cache metrics with longer TTL (1 hour)
export async function getCachedMetrics(): Promise<VoiceForgeMetrics | null> {
  if (!redis) return null;
  return redis.get<VoiceForgeMetrics>('voiceforge:metrics');
}

export async function setCachedMetrics(metrics: VoiceForgeMetrics): Promise<void> {
  if (!redis) return;
  await redis.set('voiceforge:metrics', metrics, { ex: 3600 }); // 1 hour TTL
}

// Tier-specific counters for analytics
export async function incrementTierView(tier: 'LARGE' | 'SMALL' | 'LITE'): Promise<void> {
  if (!redis) return;
  await redis.hincrby('voiceforge:analytics:tiers', tier, 1);
}

export async function getTierAnalytics(): Promise<Record<string, number>> {
  if (!redis) return {};
  return (redis.hgetall('voiceforge:analytics:tiers') as Promise<Record<string, number>>) ?? {};
}

// Session management for tier detection
export async function setSessionTier(sessionId: string, tier: string): Promise<void> {
  if (!redis) return;
  await redis.set(`voiceforge:session:${sessionId}`, tier, { ex: 3600 });
}

export async function getSessionTier(sessionId: string): Promise<string | null> {
  if (!redis) return null;
  return redis.get(`voiceforge:session:${sessionId}`);
}

// Health check cache
export async function getHealthStatus(region: string): Promise<Record<string, unknown> | null> {
  if (!redis) return null;
  return redis.get(`health:${region || 'global'}`);
}

export async function setHealthStatus(region: string, data: Record<string, unknown>): Promise<void> {
  if (!redis) return;
  await redis.set(`health:${region || 'global'}`, data, { ex: 300 });
}
