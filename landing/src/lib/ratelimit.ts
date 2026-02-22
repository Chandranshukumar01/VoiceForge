/**
 * Rate limiting utility using Upstash Ratelimit
 * Works with Vercel Edge and existing Redis instance
 * Returns null if Redis not configured (graceful degradation)
 */

import { Ratelimit } from '@upstash/ratelimit';
import { redis } from './redis';

export const ratelimit = redis
  ? new Ratelimit({
      redis,
      limiter: Ratelimit.slidingWindow(10, '10 s'),
      analytics: true,
      prefix: '@voiceforge/api',
    })
  : null;

/**
 * Check rate limit for an identifier (IP address or user ID)
 * @param identifier - IP address or user identifier
 * @returns Rate limit result with success status and remaining requests
 */
export async function checkRateLimit(
  identifier: string
): Promise<{ success: boolean; limit: number; remaining: number; reset: number }> {
  if (!ratelimit) {
    // If rate limiting not configured, allow all requests
    return { success: true, limit: Infinity, remaining: Infinity, reset: Date.now() };
  }

  const result = await ratelimit.limit(identifier);
  return {
    success: result.success,
    limit: result.limit,
    remaining: result.remaining,
    reset: result.reset,
  };
}

/**
 * Get client IP address from request
 * Works with Vercel Edge and standard Next.js requests
 */
export function getClientIP(request: Request): string {
  // Try Vercel Edge headers first
  const forwarded = request.headers.get('x-forwarded-for');
  if (forwarded) {
    return forwarded.split(',')[0].trim();
  }

  const realIP = request.headers.get('x-real-ip');
  if (realIP) {
    return realIP;
  }

  // Fallback to a default identifier
  return 'unknown';
}
