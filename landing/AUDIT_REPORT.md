# Landing Folder Deep Audit Report
Generated: February 22, 2026

## Executive Summary

- **Total Source Files**: 88 files (67 TSX, 19 TS, 2 CSS)
- **Total Lines of Code**: 10,258 lines
- **Source Code Size**: 0.36 MB
- **Total Project Size**: 1,053.5 MB (excluding node_modules)
- **Dependencies**: 26 total (15 production, 11 dev)

## 1. File Count Analysis

| Type | Count |
|------|-------|
| TSX files | 67 |
| TS files | 19 |
| CSS files | 2 |
| JS files | 0 |
| **Total** | **88** |

## 2. Size Analysis

| Category | Size |
|----------|------|
| Source code | 0.36 MB |
| Public assets | 0.01 MB |
| node_modules | 1,041.8 MB |
| Total (excl node_modules) | 1,053.5 MB |

## 3. Lines of Code Analysis

| Type | Lines |
|------|-------|
| TSX | 8,225 |
| TS | 1,888 |
| CSS | 145 |
| **Total** | **10,258** |

## 4. Component Analysis - Top 10 Largest Components

| Component | Lines | Size |
|-----------|-------|------|
| voice-interactive-demo.tsx | 773 | 29.91 KB |
| streaming-analytics-engine.tsx | 540 | 18.05 KB |
| bayesian-voice-model.tsx | 385 | 13.94 KB |
| chaos-engineering-panel.tsx | 384 | 12.66 KB |
| distributed-tracing.tsx | 375 | 12.57 KB |
| transformer-interpretability.tsx | 346 | 12.87 KB |
| metrics-dashboard.tsx | 271 | 9.35 KB |
| scroll-3d-section.tsx | 198 | 8.19 KB |
| live-activity.tsx | 197 | 6.41 KB |
| neural-visualizer.tsx | 166 | 4.97 KB |

## 5. Dependency Analysis

### Production Dependencies (15)
- @huggingface/transformers: ^3.8.1
- @react-three/drei: ^10.0.0
- @react-three/fiber: ^9.0.0
- @ricky0123/vad-web: ^0.0.29
- @types/three: ^0.173.0
- @upstash/redis: ^1.34.0
- @vercel/blob: ^0.26.0
- @vercel/edge-config: ^1.4.0
- @vercel/functions: ^1.5.0
- framer-motion: ^12.0.0
- lucide-react: ^0.460.0
- next: ^16.1.6
- react: ^19.0.0
- react-dom: ^19.0.0
- three: ^0.173.0

### Dev Dependencies (11)
- @next/bundle-analyzer: ^16.1.6
- @types/node: ^20
- @types/react: ^19
- @types/react-dom: ^19
- autoprefixer: ^10.4.20
- babel-plugin-react-compiler: ^1.0.0
- eslint: ^9
- eslint-config-next: ^16.0.0
- postcss: ^8
- tailwindcss: ^3.4.1
- typescript: ^5

## 6. Import Analysis - Most Used Packages

| Package | Import Count |
|---------|--------------|
| react | 52 |
| framer-motion | 35 |
| @react-three/fiber | 12 |
| lucide-react | 10 |
| three | 9 |
| ../utils/tier-config | 8 |
| ../components/animated-header | 7 |
| @react-three/drei | 6 |
| ../components/floating-elements | 6 |
| next/dynamic | 5 |

## 7. Performance Indicators

- **Dynamic Imports**: 26 instances
- **Client Components**: 65 components
- **Server Components**: 2 components
- **Client/Server Ratio**: 97% client, 3% server

## 8. Bundle Analysis

Run `npm run analyze` to generate detailed bundle analysis report.

## 9. Recommendations

### Code Splitting
- ✅ Good: 26 dynamic imports detected
- ⚠️ Consider: Further splitting large components (>500 lines)

### Component Size
- ⚠️ Large components detected (>300 lines):
  - voice-interactive-demo.tsx (773 lines)
  - streaming-analytics-engine.tsx (540 lines)
  - bayesian-voice-model.tsx (385 lines)
  - chaos-engineering-panel.tsx (384 lines)
  - distributed-tracing.tsx (375 lines)

### Dependencies
- ✅ Reasonable dependency count (26 total)
- ⚠️ Monitor: @huggingface/transformers (3.8.1) - large ML library
- ⚠️ Monitor: @react-three/fiber + three.js - 3D rendering libraries

### Performance
- ✅ Good use of dynamic imports for code splitting
- ⚠️ High client component ratio (97%) - consider more server components where possible
- ✅ React Compiler enabled (automatic memoization)

## 10. Usage Patterns

### Most Imported External Libraries
1. **framer-motion** (35 imports) - Animation library
2. **@react-three/fiber** (12 imports) - 3D rendering
3. **lucide-react** (10 imports) - Icons
4. **three** (9 imports) - 3D graphics

### Internal Component Usage
- Animated header components: 7 imports
- Floating elements: 6 imports
- Tier config utilities: 8 imports

## 11. Latency Considerations

### Current Optimizations
- ✅ Dynamic imports for code splitting
- ✅ React Compiler for automatic memoization
- ✅ Partial Prerendering (PPR) enabled
- ✅ Image optimization (AVIF/WebP)
- ✅ Edge caching headers configured

### Potential Improvements
- Consider lazy loading for heavy 3D components
- Implement route-based code splitting
- Optimize large ML library imports (@huggingface/transformers)
- Review framer-motion usage (35 imports - consider tree-shaking)
