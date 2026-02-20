import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';
import { geolocation } from '@vercel/functions';

export const config = {
  matcher: ['/((?!api|_next/static|_next/image|favicon.ico).*)'],
  // Fluid Compute runtime (Node.js with extended timeout)
  runtime: 'nodejs',
};

export function proxy(request: NextRequest) {
  const start = Date.now();
  const geo = geolocation(request);
  
  // Device + network capability detection
  const userAgent = request.headers.get('user-agent') || '';
  const isMobile = /Mobile|Android|iPhone/i.test(userAgent);
  const isLowPower = /Low-Power|Slow/i.test(userAgent);
  const connection = request.headers.get('ect') || '4g';
  
  // Determine optimal VoiceForge tier
  let tier: 'LARGE' | 'SMALL' | 'LITE' = 'LARGE';
  if (isMobile || connection === '2g' || connection === 'slow-2g') {
    tier = 'LITE';
  } else if (isLowPower || connection === '3g') {
    tier = 'SMALL';
  }
  
  const response = NextResponse.next({
    request: { headers: new Headers(request.headers) },
  });
  
  // Tier detection headers
  response.headers.set('x-detected-tier', tier);
  response.headers.set('x-edge-region', geo.region || 'unknown');
  response.headers.set('x-edge-country', geo.country || 'unknown');
  response.headers.set('x-proxy-latency', `${Date.now() - start}ms`);
  
  // Security headers
  response.headers.set('X-DNS-Prefetch-Control', 'on');
  response.headers.set('Strict-Transport-Security', 'max-age=63072000; includeSubDomains; preload');
  response.headers.set('X-Content-Type-Options', 'nosniff');
  
  // Tier cookie for client-side adaptation
  response.cookies.set('vf-tier', tier, {
    maxAge: 3600,
    sameSite: 'strict',
    secure: process.env.NODE_ENV === 'production',
  });
  
  return response;
}
