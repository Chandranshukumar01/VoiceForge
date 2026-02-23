import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';
import { geolocation } from '@vercel/functions';
import { randomUUID } from 'crypto';

export const config = {
    matcher: ['/((?!api|_next/static|_next/image|favicon.ico).*)'],
};

export default function proxy(request: NextRequest) {
    const start = Date.now();
    const geo = geolocation(request);

    // Generate CSP nonce for this request (cryptographically secure)
    const nonce = Buffer.from(randomUUID()).toString('base64');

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

    // Pass nonce to layout.tsx via header and meta tag
    response.headers.set('x-nonce', nonce);

    // Also set in a cookie for client-side access (if needed)
    response.cookies.set('x-nonce', nonce, {
        httpOnly: false, // Allow JS access
        sameSite: 'strict',
        secure: process.env.NODE_ENV === 'production',
        maxAge: 60, // Short-lived
    });

    // Tier detection headers
    response.headers.set('x-detected-tier', tier);
    response.headers.set('x-edge-region', geo.region || 'unknown');
    response.headers.set('x-edge-country', geo.country || 'unknown');
    response.headers.set('x-proxy-latency', `${Date.now() - start}ms`);

    // Security headers with CSP nonce
    response.headers.set('X-DNS-Prefetch-Control', 'on');
    response.headers.set('Strict-Transport-Security', 'max-age=63072000; includeSubDomains; preload');
    response.headers.set('X-Content-Type-Options', 'nosniff');
    response.headers.set('X-Frame-Options', 'DENY');
    response.headers.set('X-XSS-Protection', '1; mode=block');
    response.headers.set('Referrer-Policy', 'origin-when-cross-origin');

    // Content Security Policy with nonce and 'strict-dynamic'
    // 'strict-dynamic' allows scripts loaded by nonced scripts, reducing need for nonce on every script
    const isDevelopment = process.env.NODE_ENV === 'development';
    const csp = [
        "default-src 'self'",
        // Use nonce + strict-dynamic: scripts with nonce can load other scripts
        // This allows our inline scripts to work while maintaining security
        `script-src 'self' 'nonce-${nonce}' 'strict-dynamic' blob:${isDevelopment ? " 'unsafe-eval'" : ''}`,
        `style-src 'self' 'nonce-${nonce}' 'unsafe-inline'`, // Keep unsafe-inline for Tailwind/component styles
        "img-src 'self' data: https: blob:",
        "font-src 'self' https://cdn.jsdelivr.net",
        "connect-src 'self' https://*.hf.space https://api.github.com https://*.huggingface.co https://raw.githack.com https://raw.githubusercontent.com https://cdn.jsdelivr.net",
        "media-src 'self' blob:",
        "frame-src 'self' https://*.hf.space https://my.spline.design",
        "worker-src 'self' blob:",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
        "upgrade-insecure-requests",
    ].join('; ');

    response.headers.set('Content-Security-Policy', csp);

    // Tier cookie for client-side adaptation
    response.cookies.set('vf-tier', tier, {
        maxAge: 3600,
        sameSite: 'strict',
        secure: process.env.NODE_ENV === 'production',
    });

    return response;
}
