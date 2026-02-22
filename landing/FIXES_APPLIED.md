# Fixes Applied (Audit + Expert Analysis + Benchmarks)
**Date**: February 22, 2026

All changes were made **without removing features or sacrificing functionality**. Build passes; Redis build-time warnings eliminated.

---

## 1. Next.js config (from EXPERT_ANALYSIS + docs)

- **Removed deprecated `swcMinify`**  
  Next.js 16 uses Turbopack by default; `swcMinify` is obsolete and was removed to avoid confusion and invalid config.

- **Kept experimental optimizations**
  - `experimental.webpackMemoryOptimizations: true` – lower build memory.
  - `experimental.optimizePackageImports: ['framer-motion', 'lucide-react', '@react-three/fiber', '@react-three/drei']` – better tree-shaking, same features.

**File**: `landing/next.config.ts`

---

## 2. Error boundaries (from EXPERT_ANALYSIS – “Missing Error Boundaries”)

- **New component**: `ErrorBoundary` (class component, as required by React).
  - Uses `getDerivedStateFromError` and `componentDidCatch`.
  - Optional `fallback` and `onError` props; no behavior removed.

- **Usage**: `ClientOverlays` wraps `MetricsDashboard` and `LiveActivity` each in its own `ErrorBoundary` with `fallback={null}` so one failing overlay doesn’t break the other or the page.

**Files**:  
- `landing/src/app/components/error-boundary.tsx` (new)  
- `landing/src/app/components/client-overlays.tsx` (wraps overlays)

---

## 3. Dark mode / theme (from EXPERT_ANALYSIS + AUDIT)

- **Hydration-safe theme**
  - Inline script in `<head>` runs before paint and sets `document.documentElement` class from `localStorage` or `prefers-color-scheme`, avoiding flash and hydration mismatch.
  - `DarkModeToggle` uses a `mounted` state and only reads theme from the DOM after mount (no `localStorage` on server). Placeholder div before mount to avoid layout shift.
  - `applyTheme` uses a try/catch around `localStorage.setItem` for edge cases.

- **Accessibility**
  - Button has `type="button"` and `aria-label`; icons use `aria-hidden`.

**Files**:  
- `landing/src/app/layout.tsx` (theme script in head)  
- `landing/src/app/components/dark-mode-toggle.tsx` (mounted state, safe localStorage, a11y)

---

## 4. Redis / KV (build warnings + BENCHMARKS – no sacrifice)

- **Lazy / conditional Redis usage**
  - Redis is only instantiated when both `KV_REST_API_URL` and `KV_REST_API_TOKEN` are set (`getRedis()` pattern).  
  - If Redis is not configured, all KV/API functions no-op or return defaults (e.g. `null`, `{}`).  
  - This removes Upstash “url/token missing” console warnings during build and static generation, without removing Redis when env is set.

**Files**:  
- `landing/src/lib/kv.ts` – `getRedis()`, `_redis`; all exports guard with `if (!_redis)`.
- `landing/src/app/api/github-stats/route.ts` – `getRedis()`, cache read/set only when `redis` is non-null.
- `landing/src/app/api/health/route.ts` – `getRedis()`, cache read/set only when `redis` is non-null; `request` renamed to `_request` where unused.
- `landing/src/app/api/cron/warmup/route.ts` – `getRedis()`, `redis.set` only when `redis` is non-null.

---

## 5. Health API type safety

- **Cache check**: When reading `health:status` from Redis, the cached value is checked for `timestamp` and type before use, avoiding unsafe `(cached as any).timestamp`.

**File**: `landing/src/app/api/health/route.ts`

---

## Verification

- **Build**: `npm run build` – **passes** (no Redis warnings).
- **Lint**: No new lint errors in modified files (Next.js `npm run lint` may still report project-directory issues unrelated to these edits).
- **Behavior**: No features removed; error boundaries add resilience; theme and Redis work with or without env.

---

## References

- AUDIT_REPORT.md – file/size/LOC and recommendations.  
- EXPERT_ANALYSIS_AND_FIXES.md – issues and fixes.  
- BENCHMARKS.md – performance and memory budgets; fixes keep behavior and budgets intact.
