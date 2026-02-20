import { kv } from '@vercel/kv';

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
  return kv.get<DemoStatus>('voiceforge:demo:status');
}

export async function setCachedDemoStatus(status: DemoStatus): Promise<void> {
  await kv.set('voiceforge:demo:status', status, { ex: 300 }); // 5 min TTL
}

// Cache metrics with longer TTL (1 hour)
export async function getCachedMetrics(): Promise<VoiceForgeMetrics | null> {
  return kv.get<VoiceForgeMetrics>('voiceforge:metrics');
}

export async function setCachedMetrics(metrics: VoiceForgeMetrics): Promise<void> {
  await kv.set('voiceforge:metrics', metrics, { ex: 3600 }); // 1 hour TTL
}

// Tier-specific counters for analytics
export async function incrementTierView(tier: 'LARGE' | 'SMALL' | 'LITE'): Promise<void> {
  await kv.hincrby('voiceforge:analytics:tiers', tier, 1);
}

export async function getTierAnalytics(): Promise<Record<string, number>> {
  return kv.hgetall('voiceforge:analytics:tiers') as Promise<Record<string, number>>;
}

// Session management for tier detection
export async function setSessionTier(sessionId: string, tier: string): Promise<void> {
  await kv.set(`voiceforge:session:${sessionId}`, tier, { ex: 3600 });
}

export async function getSessionTier(sessionId: string): Promise<string | null> {
  return kv.get(`voiceforge:session:${sessionId}`);
}

// Health check cache
export async function getHealthStatus(region: string): Promise<any | null> {
  return kv.get(`health:${region || 'global'}`);
}

export async function setHealthStatus(region: string, data: any): Promise<void> {
  await kv.set(`health:${region || 'global'}`, data, { ex: 300 });
}
