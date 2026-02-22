import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Bundle analyzer - enabled via ANALYZE=true env var
  ...(process.env.ANALYZE === 'true' && {
    webpack: (config) => {
      config.plugins.push(
        new (require('webpack-bundle-analyzer').BundleAnalyzerPlugin)({
          analyzerMode: 'static',
          openAnalyzer: false,
          reportFilename: '.next/analyze/client.html',
        })
      );
      return config;
    },
  }),
  // Turbopack is DEFAULT in Next.js 16 - no flag needed
  turbopack: {
    resolveExtensions: ['.mdx', '.tsx', '.ts', '.jsx', '.js', '.json'],
  },
  
  // React Compiler (stable in Next.js 16) - Automatic memoization
  reactCompiler: true,
  
  // Partial Prerendering (PPR) - Static shell + dynamic streaming
  cacheComponents: true,
  
  // Experimental optimizations for memory and bundle size (no features removed)
  experimental: {
    // Reduce build-time memory usage (Next.js 15+)
    webpackMemoryOptimizations: true,
    // Optimize package imports for better tree-shaking (smaller bundles, same features)
    optimizePackageImports: [
      'framer-motion',
      'lucide-react',
      '@react-three/fiber',
      '@react-three/drei',
    ],
  },

  // Image optimization
  images: {
    formats: ['image/avif', 'image/webp'],
    remotePatterns: [
      { hostname: 'huggingface.co' },
      { hostname: 'github.com' },
      { hostname: 'avatars.githubusercontent.com' },
      { hostname: 'prod.spline.design' },
    ],
  },
  
  // Security headers + Vercel Edge caching
  async headers() {
    return [
      {
        source: '/:path*',
        headers: [
          { key: 'X-DNS-Prefetch-Control', value: 'on' },
          { key: 'Strict-Transport-Security', value: 'max-age=63072000; includeSubDomains; preload' },
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'X-XSS-Protection', value: '1; mode=block' },
          { key: 'Referrer-Policy', value: 'origin-when-cross-origin' },
          // CSP is now handled by proxy.ts with nonce support
          // This header is a fallback for static assets
          {
            key: 'Content-Security-Policy',
            value: "default-src 'self'; script-src 'self' 'strict-dynamic' blob:; style-src 'self'; img-src 'self' data: https: blob:; font-src 'self' https://cdn.jsdelivr.net; connect-src 'self' https://*.hf.space https://api.github.com https://*.huggingface.co https://raw.githack.com https://raw.githubusercontent.com https://cdn.jsdelivr.net; media-src 'self' blob:; frame-src 'self' https://*.hf.space https://my.spline.design; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests;"
          },
          // Vercel Edge caching for static assets
          {
            key: 'Cache-Control',
            value: 'public, max-age=31536000, immutable',
          },
        ],
      },
      {
        source: '/api/:path*',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, s-maxage=60, stale-while-revalidate=300',
          },
        ],
      },
    ];
  },
  
  // Rewrites (app/demo/page.tsx serves /demo; no rewrite for /demo)
  async rewrites() {
    return [
      {
        source: '/github',
        destination: 'https://github.com/Chandranshukumar01/VoiceForge',
      },
    ];
  },
};

export default nextConfig;
