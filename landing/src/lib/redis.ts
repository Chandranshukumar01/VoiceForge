/**
 * Shared Redis utility - prevents code duplication
 * All API routes should import from here
 */

import { Redis } from '@upstash/redis';

/**
 * Get Redis instance if configured, otherwise returns null
 * Safe to use in build-time (returns null if env vars missing)
 */
export function getRedis(): Redis | null {
  const url = process.env.KV_REST_API_URL;
  const token = process.env.KV_REST_API_TOKEN;
  if (url && token) {
    return new Redis({ url, token });
  }
  return null;
}

/**
 * Singleton Redis instance
 * Use this in API routes: `if (redis) await redis.get(...)`
 */
export const redis = getRedis();
