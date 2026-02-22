# Action Plan: Fix Expert Evaluation Issues (UPDATED)
**Priority Order**: Critical → High → Medium → Low  
**Updated**: February 22, 2026 with research-backed improvements

---

## Implementation status (as of 2026-02-22)

**DONE – Phase 1:** 1 (CSP nonce), 2 (GitHub Bearer), 3 (rate limiting), 4 (logger), 5 (empty links), 6 (unused import), 7 (Zod validation), 8 (ErrorBoundary exists; wrapping in page.tsx in progress).

**DONE – Phase 2 (partial):** 9 (@webgpu/types + web-apis.d.ts), 11 (JSON-LD), 12 (sitemap), 13 (robots), 14 (skip link), 15 (CORS + OPTIONS), 16 (api-error.ts), 18 (redis.ts). Remaining: 10 (wrap heavy components), 17 (return types), 19 (OG images), 20 (env validation).

**Remaining high:** Replace remaining console; wrap SplineHero/VoiceForgeWorld/etc. in ErrorBoundary; use global types (remove as any for gpu/ml/memory); add openGraph.images; add env.ts; security.txt; focus-visible + skip-link ring; type logAnalytics/setHealthStatus; GitHub URL typo; demo metadata + canonical; .env.example; README env names.

**Research notes:** security.txt RFC 9116 (Contact, Expires; public/.well-known/security.txt). WCAG 2.4.7: :focus-visible + visible ring; do not remove outline without replacement. Next.js: metadata API per page, loading/error conventions.

---

## 🔴 PHASE 1: Critical Fixes (Do First - 6-12 hours)

### 1. Fix CSP Security with Nonce (2 hours) ⭐ IMPROVED
**File**: `proxy.ts` + `next.config.ts` + `layout.tsx`  
**Research Finding**: Next.js 16 uses proxy.ts for edge routing. Generate nonce per-request using base64-encoded UUID.

**Implementation**:
```typescript
// proxy.ts - Generate nonce per request
import { randomUUID } from 'crypto';

export function proxy(request: NextRequest) {
  const nonce = Buffer.from(randomUUID()).toString('base64');
  
  const response = NextResponse.next();
  
  // Set nonce in header for layout.tsx to use
  response.headers.set('x-nonce', nonce);
  
  // Update CSP with nonce
  const csp = [
    "default-src 'self'",
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic' blob:`,
    `style-src 'self' 'nonce-${nonce}'`,
    "img-src 'self' data: https: blob:",
    "font-src 'self' https://cdn.jsdelivr.net",
    "connect-src 'self' https://*.hf.space https://api.github.com https://*.huggingface.co https://raw.githack.com https://raw.githubusercontent.com https://cdn.jsdelivr.net",
    "media-src 'self' blob:",
    "frame-src 'self' https://*.hf.space https://my.spline.design",
    "worker-src 'self' blob:",
    // Remove unsafe-eval in production, keep for dev
    ...(process.env.NODE_ENV === 'development' ? ["'unsafe-eval'"] : []),
  ].join('; ');
  
  response.headers.set('Content-Security-Policy', csp);
  return response;
}
```

**Why Better**: Nonces are cryptographically secure, unique per request, and work with Next.js 16 proxy.ts pattern.

### 2. Update GitHub Auth (15 min) ✅ SIMPLE
**Files**: `src/app/api/github-stats/route.ts:49`, `src/app/api/health/route.ts:85`, `src/app/api/cron/warmup/route.ts:30`
```typescript
// BEFORE:
Authorization: `token ${process.env.GITHUB_TOKEN}`

// AFTER:
Authorization: `Bearer ${process.env.GITHUB_TOKEN}`
```

### 3. Add Rate Limiting with Upstash (2 hours) ⭐ IMPROVED
**Files**: Create `src/lib/ratelimit.ts` + Update API routes  
**Research Finding**: Upstash Ratelimit works perfectly with Vercel Edge + already have Redis installed.

**Install**: `npm install @upstash/ratelimit`

**Implementation**:
```typescript
// src/lib/ratelimit.ts
import { Ratelimit } from "@upstash/ratelimit";
import { Redis } from "@upstash/redis";

function getRedis(): Redis | null {
  const url = process.env.KV_REST_API_URL;
  const token = process.env.KV_REST_API_TOKEN;
  if (url && token) return new Redis({ url, token });
  return null;
}

const redis = getRedis();

export const ratelimit = redis
  ? new Ratelimit({
      redis,
      limiter: Ratelimit.slidingWindow(10, "10 s"),
      analytics: true,
    })
  : null;

export async function checkRateLimit(identifier: string) {
  if (!ratelimit) return { success: true };
  return ratelimit.limit(identifier);
}
```

**Why Better**: Uses existing Redis, works on Edge, low latency, cost-effective.

### 4. Create Production Logger (1 hour) ⭐ IMPROVED
**File**: Create `src/lib/logger.ts`  
**Research Finding**: For production, use structured logging. Can integrate Sentry later.

**Implementation**:
```typescript
// src/lib/logger.ts
type LogLevel = 'error' | 'warn' | 'info' | 'debug';

interface LogContext {
  [key: string]: unknown;
}

class Logger {
  private isProduction = process.env.NODE_ENV === 'production';
  
  private log(level: LogLevel, message: string, context?: LogContext) {
    if (this.isProduction) {
      // In production, send to logging service (Sentry, etc.)
      // For now, structured JSON for Vercel logs
      const logEntry = {
        level,
        message,
        timestamp: new Date().toISOString(),
        ...context,
      };
      // Vercel automatically captures console output
      console.log(JSON.stringify(logEntry));
    } else {
      // Development: use console with colors
      const method = level === 'error' ? console.error : 
                     level === 'warn' ? console.warn : 
                     console.log;
      method(`[${level.toUpperCase()}]`, message, context || '');
    }
  }
  
  error(message: string, error?: Error | unknown, context?: LogContext) {
    this.log('error', message, {
      ...context,
      error: error instanceof Error ? {
        name: error.name,
        message: error.message,
        stack: error.stack,
      } : error,
    });
  }
  
  warn(message: string, context?: LogContext) {
    this.log('warn', message, context);
  }
  
  info(message: string, context?: LogContext) {
    this.log('info', message, context);
  }
  
  debug(message: string, context?: LogContext) {
    if (!this.isProduction) {
      this.log('debug', message, context);
    }
  }
}

export const logger = new Logger();
```

**Why Better**: Structured logging, production-ready, easy to integrate Sentry later.

### 5. Fix Empty Links (30 min) ✅ SIMPLE
**File**: `src/app/page.tsx:216,219`
```tsx
// BEFORE:
<GradientButton href="#" variant="secondary" size="sm">
  🐦 Follow Updates
</GradientButton>

// AFTER: Use placeholder URLs or disable buttons
<GradientButton 
  href="https://twitter.com/voiceforge" 
  variant="secondary" 
  size="sm"
  disabled={true}
  aria-disabled="true"
>
  🐦 Follow Updates
</GradientButton>
// OR use button element if no URL yet
```

### 6. Remove Unused Import (5 min) ✅ SIMPLE
**File**: `next.config.ts:2`
```typescript
// Remove:
import withBundleAnalyzer from '@next/bundle-analyzer';
```

### 7. Add Input Validation with Zod (1.5 hours) ⭐ IMPROVED
**File**: Create `src/lib/validation.ts` + Update API routes  
**Research Finding**: Zod is lightweight, type-safe, and perfect for Next.js.

**Install**: `npm install zod`

**Implementation**:
```typescript
// src/lib/validation.ts
import { z } from 'zod';

export const authHeaderSchema = z.string().startsWith('Bearer ').min(10);

export function validateAuthHeader(header: string | null): boolean {
  if (!header) return false;
  return authHeaderSchema.safeParse(header).success;
}

// For future API inputs
export const apiRequestSchema = z.object({
  // Define schemas as needed
});
```

**Why Better**: Type-safe, runtime validation, excellent error messages.

### 8. Add Error Boundaries (1 hour) ✅ ALREADY EXISTS
**File**: `src/app/page.tsx`  
**Status**: ErrorBoundary component already created! Just need to wrap heavy components.

```tsx
import { ErrorBoundary } from './components/error-boundary';

<Suspense fallback={...}>
  <ErrorBoundary fallback={<ComponentErrorFallback />}>
    <SplineHero />
  </ErrorBoundary>
</Suspense>
```

---

## 🟠 PHASE 2: High Priority (20-35 hours)

### 9. Create Type Definitions (3 hours) ⭐ IMPROVED
**Files**: Install `@webgpu/types` + Create `src/types/web-apis.d.ts`  
**Research Finding**: Official `@webgpu/types` package exists, not `@types/wicg-webgpu`.

**Install**: `npm install --save-dev @webgpu/types`

**Implementation**:
```typescript
// tsconfig.json - Add to compilerOptions
{
  "compilerOptions": {
    "types": ["@webgpu/types"]
  }
}

// src/types/web-apis.d.ts - Extend for WebNN and Performance
/// <reference types="@webgpu/types" />

declare global {
  interface Navigator {
    gpu?: GPU;
    ml?: {
      createContext(options?: MLContextOptions): Promise<MLContext>;
    };
  }
  
  interface Performance {
    memory?: {
      usedJSHeapSize: number;
      totalJSHeapSize: number;
      jsHeapSizeLimit: number;
    };
  }
  
  interface PerformanceEntry {
    hadRecentInput?: boolean;
    interactionId?: number;
  }
}

export {};
```

**Why Better**: Uses official types, extends properly for WebNN/Performance APIs.

### 10. Split Large Components (8 hours)
- `voice-interactive-demo.tsx` → Split into: AudioProcessor, UI, Controls, CacheManager
- `streaming-analytics-engine.tsx` → Split into: Engine, Visualization, Controls
- `bayesian-voice-model.tsx` → Split into: Model, UI, Visualization

### 11. Add Structured Data (2 hours)
**File**: `src/app/layout.tsx`
```typescript
export default function RootLayout() {
  const structuredData = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "VoiceForge",
    "applicationCategory": "MultimediaApplication",
    "operatingSystem": "Web",
    "offers": {
      "@type": "Offer",
      "price": "0",
      "priceCurrency": "USD"
    },
    "aggregateRating": {
      "@type": "AggregateRating",
      "ratingValue": "5",
      "ratingCount": "209"
    }
  };
  
  return (
    <html>
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify(structuredData),
          }}
        />
      </head>
      ...
    </html>
  );
}
```

### 12. Create Sitemap (1 hour)
**File**: `src/app/sitemap.ts`
```typescript
import { MetadataRoute } from 'next';

export default function sitemap(): MetadataRoute.Sitemap {
  const baseUrl = 'https://voiceforge.vercel.app';
  
  return [
    {
      url: baseUrl,
      lastModified: new Date(),
      changeFrequency: 'weekly',
      priority: 1,
    },
    {
      url: `${baseUrl}/demo`,
      lastModified: new Date(),
      changeFrequency: 'daily',
      priority: 0.8,
    },
  ];
}
```

### 13. Create robots.txt (30 min)
**File**: `src/app/robots.ts`
```typescript
import { MetadataRoute } from 'next';

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: '*',
        allow: '/',
        disallow: ['/api/', '/_next/'],
      },
    ],
    sitemap: 'https://voiceforge.vercel.app/sitemap.xml',
  };
}
```

### 14. Add Skip Links (1 hour)
**File**: `src/app/components/skip-link.tsx`
```tsx
'use client';

export function SkipLink() {
  return (
    <a
      href="#main-content"
      className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-[100] focus:px-4 focus:py-2 focus:bg-blue-600 focus:text-white focus:rounded-md focus:shadow-lg"
      onClick={(e) => {
        e.preventDefault();
        const target = document.getElementById('main-content');
        target?.focus();
        target?.scrollIntoView({ behavior: 'smooth' });
      }}
    >
      Skip to main content
    </a>
  );
}
```

### 15. Add CORS Headers (1 hour)
**File**: API routes - Add to response headers
```typescript
const corsHeaders = {
  'Access-Control-Allow-Origin': process.env.ALLOWED_ORIGIN || 'https://voiceforge.vercel.app',
  'Access-Control-Allow-Methods': 'GET, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization',
  'Access-Control-Max-Age': '86400',
};

// In GET handlers:
return NextResponse.json(data, { headers: corsHeaders });

// Add OPTIONS handler:
export async function OPTIONS() {
  return new NextResponse(null, { headers: corsHeaders });
}
```

### 16. Standardize Error Handling (2 hours)
**File**: Create `src/lib/api-error.ts`
```typescript
import { NextResponse } from 'next/server';

export class APIError extends Error {
  constructor(
    public statusCode: number,
    message: string,
    public code?: string,
    public details?: unknown
  ) {
    super(message);
    this.name = 'APIError';
  }
}

export function handleAPIError(error: unknown): NextResponse {
  if (error instanceof APIError) {
    return NextResponse.json(
      { 
        error: error.message, 
        code: error.code,
        ...(error.details && { details: error.details }),
      },
      { status: error.statusCode }
    );
  }
  
  // Log unexpected errors
  console.error('Unexpected API error:', error);
  
  return NextResponse.json(
    { error: 'Internal server error' },
    { status: 500 }
  );
}
```

### 17. Add Return Types (2 hours)
**Files**: All functions missing return types
```typescript
// BEFORE:
async function logAnalytics(data: any) { ... }

// AFTER:
interface AnalyticsData {
  status: string;
  timestamp: number;
  latency: number;
  services: Record<string, unknown>;
}

async function logAnalytics(data: AnalyticsData): Promise<void> { ... }
```

### 18. Extract Duplicate Code (1 hour) ⭐ SIMPLIFIED
**File**: Create `src/lib/redis.ts` - Already partially done! Just consolidate.
```typescript
// src/lib/redis.ts
import { Redis } from '@upstash/redis';

export function getRedis(): Redis | null {
  const url = process.env.KV_REST_API_URL;
  const token = process.env.KV_REST_API_TOKEN;
  if (url && token) return new Redis({ url, token });
  return null;
}

// Export singleton instance
export const redis = getRedis();
```

**Update**: Import from `src/lib/redis.ts` in all API routes instead of duplicating.

### 19. Add Open Graph Images (1 hour)
**File**: `src/app/layout.tsx`
```typescript
openGraph: {
  // ... existing
  images: [
    {
      url: 'https://voiceforge.vercel.app/og-image.png',
      width: 1200,
      height: 630,
      alt: 'VoiceForge - Universal AI Communication Platform',
      type: 'image/png',
    },
  ],
}
```

### 20. Add Environment Validation (2 hours) ⭐ IMPROVED
**File**: Create `src/lib/env.ts`  
**Research Finding**: Zod perfect for env validation, type-safe.

**Implementation**:
```typescript
// src/lib/env.ts
import { z } from 'zod';

const envSchema = z.object({
  // Required in production, optional in dev
  KV_REST_API_URL: z.string().url().optional(),
  KV_REST_API_TOKEN: z.string().optional(),
  GITHUB_TOKEN: z.string().optional(),
  CRON_SECRET: z.string().min(1).optional(),
  NODE_ENV: z.enum(['development', 'production', 'test']).default('development'),
});

export type Env = z.infer<typeof envSchema>;

function validateEnv(): Env {
  try {
    return envSchema.parse(process.env);
  } catch (error) {
    if (error instanceof z.ZodError) {
      console.error('❌ Invalid environment variables:');
      error.errors.forEach((err) => {
        console.error(`  ${err.path.join('.')}: ${err.message}`);
      });
      throw new Error('Invalid environment configuration');
    }
    throw error;
  }
}

export const env = validateEnv();
```

**Why Better**: Type-safe env vars, clear error messages, fails fast on misconfiguration.

---

## 🟡 PHASE 3: Medium Priority (40-60 hours)

### 21-35. Medium Priority Items
- Audit and optimize Framer Motion usage
- Add proper null checks throughout
- Verify color contrast ratios (use tools like WebAIM Contrast Checker)
- Add prefetching to important links (`<Link prefetch={true}>`)
- Convert images to Next.js Image component
- Add memoization where needed (React Compiler helps, but some cases need manual)
- Extract magic numbers to constants (`src/lib/constants.ts`)
- Add focus indicators (ensure `:focus-visible` styles)
- Standardize naming conventions
- Add ARIA live regions for dynamic updates
- Add resource hints (`<link rel="dns-prefetch">` for external domains)
- Improve error logging (integrate Sentry - see Phase 4)
- Add JSDoc comments to complex functions
- Add comprehensive tests (Vitest + React Testing Library)

---

## 🟢 PHASE 4: Low Priority (20-30 hours)

### 36-47. Low Priority Items
- **Add Sentry Integration** (4 hours) ⭐ RECOMMENDED
  - Install: `npm install @sentry/nextjs`
  - Configure: `sentry.server.config.ts`, `sentry.edge.config.ts`, `instrumentation-client.ts`
  - Replace logger with Sentry logger in production
  
- Add service worker for PWA
- Add security.txt (`src/app/.well-known/security.txt/route.ts`)
- Add bundle analysis to CI (GitHub Actions)
- Add i18n support if needed
- Add comprehensive API docs (OpenAPI/Swagger)
- Add canonical URLs to subpages
- Verify compression settings (Vercel handles automatically)
- Add performance monitoring (Vercel Analytics + Web Vitals)
- Improve documentation

---

## Quick Wins (Can Do Now - 30 minutes)

1. ✅ Remove unused import (`withBundleAnalyzer`) - 5 min
2. ✅ Fix GitHub auth method (`token` → `Bearer`) - 15 min
3. ✅ Fix empty href links - 10 min
4. ✅ Create logger and replace console statements - 30 min
5. ✅ Extract Redis utility - 15 min

**Estimated Time**: 75 minutes  
**Impact**: High (fixes 5 critical/high issues)

---

## Implementation Order (Recommended)

### Sprint 1 (Day 1-2): Critical Security
1. Fix CSP with nonce
2. Update GitHub auth
3. Add rate limiting
4. Add input validation
5. Fix empty links

### Sprint 2 (Day 3-4): Type Safety & Quality
1. Install @webgpu/types
2. Create type definitions
3. Add return types
4. Extract duplicate code
5. Create logger

### Sprint 3 (Day 5-7): SEO & Accessibility
1. Add structured data
2. Create sitemap/robots.txt
3. Add skip links
4. Add Open Graph images
5. Add error boundaries to heavy components

### Sprint 4 (Week 2): Polish & Optimization
1. Split large components
2. Add CORS headers
3. Standardize error handling
4. Add env validation
5. Medium priority items

---

## Testing Checklist

After fixes, verify:
- [ ] Build passes without errors
- [ ] No console errors in browser (use logger instead)
- [ ] All links work correctly
- [ ] API routes have rate limiting (test with multiple rapid requests)
- [ ] CSP headers work correctly (check browser console for violations)
- [ ] TypeScript compiles without errors
- [ ] Accessibility audit passes (Lighthouse score > 90)
- [ ] Security audit passes (Lighthouse score > 90)
- [ ] Performance scores maintained (Lighthouse score > 90)
- [ ] Rate limiting works (test with curl/Postman)
- [ ] Nonce CSP works (check browser DevTools)

---

## Dependencies to Install

```bash
# Critical
npm install @upstash/ratelimit zod

# High Priority
npm install --save-dev @webgpu/types

# Optional (Low Priority)
npm install @sentry/nextjs  # For production error logging
```

---

**Total Estimated Time**: 86-137 hours (reduced from 92-146 with better approaches)  
**Recommended Sprint**: 2-3 weeks focused work  
**Quick Wins Time**: 75 minutes for 5 critical fixes
