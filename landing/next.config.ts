import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Turbopack is DEFAULT in Next.js 16 - no flag needed
  turbopack: {
    resolveExtensions: ['.mdx', '.tsx', '.ts', '.jsx', '.js', '.json'],
  },
  
  // React Compiler (stable in Next.js 16)
  experimental: {
    reactCompiler: true,
    dynamicIO: true,
    inlineCss: true,
    optimizePackageImports: ['framer-motion', 'lucide-react'],
  },
  
  // Image optimization
  images: {
    formats: ['image/avif', 'image/webp'],
    remotePatterns: [
      { hostname: 'huggingface.co' },
      { hostname: 'github.com' },
      { hostname: 'avatars.githubusercontent.com' },
    ],
  },
  
  // Metadata
  metadataBase: new URL('https://voiceforge.vercel.app'),
  
  // Security headers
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
        ],
      },
    ];
  },
  
  // Rewrites for HF Space and GitHub
  async rewrites() {
    return [
      {
        source: '/demo',
        destination: 'https://huggingface.co/spaces/Chandranshukumar01/VoiceForge',
      },
      {
        source: '/github',
        destination: 'https://github.com/Chandranshukumar01/VoiceForge',
      },
    ];
  },
};

export default nextConfig;
