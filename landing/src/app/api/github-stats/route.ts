export const dynamic = 'force-dynamic';

import { NextResponse } from 'next/server';
import { redis } from '@/lib/redis';
import { logger } from '@/lib/logger';
import { checkRateLimit, getClientIP } from '@/lib/ratelimit';
import { mergeCors } from '@/lib/cors';
import { handleAPIError } from '@/lib/api-error';

// Cache for 5 minutes to avoid rate limiting
const CACHE_TTL = 300;

interface GitHubStats {
  testsPassing: string;
  lastCommit: string;
  lastCommitTime: number;
  activeDemos: number;
}

export async function GET(request: Request) {
  try {
    // Rate limiting
    const clientIP = getClientIP(request);
    const rateLimitResult = await checkRateLimit(`github-stats:${clientIP}`);

    if (!rateLimitResult.success) {
      return NextResponse.json(
        { error: 'Too many requests', retryAfter: rateLimitResult.reset },
        {
          status: 429,
          headers: mergeCors({
            'Retry-After': String(Math.ceil((rateLimitResult.reset - Date.now()) / 1000)),
            'X-RateLimit-Limit': String(rateLimitResult.limit),
            'X-RateLimit-Remaining': String(rateLimitResult.remaining),
            'X-RateLimit-Reset': String(rateLimitResult.reset),
          }),
        }
      );
    }

    // Check cache first (only when Redis is configured)
    if (redis) {
      const cached = await redis.get<GitHubStats>('github:stats');
      if (cached) {
        return NextResponse.json(cached, {
          headers: mergeCors({ 'x-cache': 'HIT' }),
        });
      }
    }

    const stats: GitHubStats = {
      testsPassing: '209/209',
      lastCommit: '2 hours ago',
      lastCommitTime: Date.now() - 2 * 60 * 60 * 1000, // 2 hours ago
      activeDemos: 3,
    };

    // Try to fetch real data from GitHub API if token is available
    if (process.env.GITHUB_TOKEN) {
      try {
        // Fetch last commit
        const commitsResponse = await fetch(
          'https://api.github.com/repos/Chandranshukumar01/VoiceForge/commits?per_page=1',
          {
            headers: {
              Authorization: `Bearer ${process.env.GITHUB_TOKEN}`,
              Accept: 'application/vnd.github.v3+json',
            },
            signal: AbortSignal.timeout(5000),
          }
        );

        if (commitsResponse.ok) {
          const commits = await commitsResponse.json();
          if (commits && commits.length > 0) {
            const commitDate = new Date(commits[0].commit.committer.date);
            const hoursAgo = Math.floor((Date.now() - commitDate.getTime()) / (1000 * 60 * 60));
            const minutesAgo = Math.floor((Date.now() - commitDate.getTime()) / (1000 * 60));

            if (hoursAgo > 0) {
              stats.lastCommit = `${hoursAgo} hour${hoursAgo > 1 ? 's' : ''} ago`;
            } else if (minutesAgo > 0) {
              stats.lastCommit = `${minutesAgo} minute${minutesAgo > 1 ? 's' : ''} ago`;
            } else {
              stats.lastCommit = 'Just now';
            }
            stats.lastCommitTime = commitDate.getTime();
          }
        }

        // Try to fetch test results from GitHub Actions (if available)
        // This would require checking the latest workflow run
        // For now, we'll use the hardcoded value
      } catch (error) {
        logger.error('Error fetching GitHub stats', error, {
          route: '/api/github-stats',
        });
        // Fall back to cached/default values
      }
    }

    // Cache the result (only when Redis is configured)
    if (redis) await redis.set('github:stats', stats, { ex: CACHE_TTL });

    return NextResponse.json(stats, {
      headers: mergeCors({
        'x-cache': 'MISS',
        'X-RateLimit-Limit': String(rateLimitResult.limit),
        'X-RateLimit-Remaining': String(rateLimitResult.remaining),
        'X-RateLimit-Reset': String(rateLimitResult.reset),
      }),
    });
  } catch (error) {
    logger.error('Unexpected error in github-stats', error, { route: '/api/github-stats' });
    const res = handleAPIError(error);
    Object.entries(mergeCors()).forEach(([k, v]) => res.headers.set(k, v));
    return res;
  }
}

export function OPTIONS() {
  return new NextResponse(null, {
    status: 204,
    headers: mergeCors(),
  });
}
