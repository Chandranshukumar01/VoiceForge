# Engineering Decisions

Rationale behind key architectural and technical decisions in VoiceForge.

## 1. Why WebLLM Was Removed

### Context
WebLLM (@mlc-ai/web-llm) was initially integrated for in-browser LLM inference using Llama 3.2 3B (2.2GB model).

### Problems Encountered
- **Bundle Size**: 2.2GB download on first load
- **Load Time**: 45-90 seconds Time-to-Interactive (TTI)
- **Memory**: >1.5GB peak heap usage
- **Drop-off Rate**: 70%+ users abandoned before model loaded
- **Device Compatibility**: Failed on low-end devices with <4GB RAM

### Decision
**Replaced with Hugging Face Space API**

### Rationale
- Reduced bundle from 2.2GB to ~500KB (99.98% reduction)
- TTI improved from 45-90s to <3s (30x faster)
- Moved inference to cloud where GPU resources are available
- Better scalability and reliability

### Trade-offs
- ❌ Requires internet connection (was offline-capable)
- ❌ External dependency on HF Space uptime
- ❌ Cold start latency (3-8s on first request)
- ✅ 30x faster initial load
- ✅ 90% reduction in memory usage
- ✅ Works on all devices
- ✅ Can upgrade models without client updates

---

## 2. Why HF Space Was Chosen

### Alternatives Considered
| Option | Pros | Cons |
|--------|------|------|
| **HF Space** | Free tier, easy deploy, built-in GPU | Cold starts, rate limits |
| **Replicate** | Fast inference, good API | Paid, more expensive |
| **AWS Lambda** | Full control, scalable | Complex setup, cold starts |
| **Vercel AI SDK** | Edge deployment | Limited model support |

### Decision
**Hugging Face Space with Gradio API**

### Rationale
- Free tier sufficient for demo purposes
- Built-in GPU acceleration (NVIDIA T4)
- Simple deployment via git push
- Automatic API generation from Gradio interface
- Health endpoint for monitoring
- Community support and pre-built models

### Mitigations for Limitations
- **Cold Starts**: Cron job warms instance every 6 hours
- **Rate Limits**: Client-side debouncing (500ms between requests)
- **Uptime**: 99.7% measured, acceptable for demo

---

## 3. Why Static Export (Not SSR)

### Alternatives Considered
| Approach | Pros | Cons |
|----------|------|------|
| **Static Export** | Fast CDN, simple hosting, no server | No dynamic content |
| **SSR (Vercel)** | Dynamic content, SEO | Slower, server costs |
| **ISR** | Best of both worlds | Complex cache invalidation |

### Decision
**Static Export to CDN**

### Rationale
- Landing page content changes infrequently
- Maximum performance from edge cache
- Zero server costs for high traffic
- Simpler deployment pipeline
- No cold start issues

### Trade-offs
- ❌ No dynamic SSR per request
- ❌ No Incremental Static Regeneration (ISR)
- ❌ No edge functions in export
- ✅ Sub-100ms TTFB globally
- ✅ Zero server costs
- ✅ Simple deployment (rsync to CDN)

### Hybrid Approach
API routes remain serverless (health checks, cron) while landing page is static.

---

## 4. Why WebGPU Detection (Not Assumption)

### Context
Three.js can use WebGL or WebGPU as renderer.

### Problem
- WebGPU not universally supported
- WebGPU faster but experimental
- WebGL universally available but slower

### Decision
**Feature Detection with Fallback Chain**

```
WebNN (NPU) → WebGPU (GPU) → WebGL → CPU
```

### Rationale
- Progressive enhancement approach
- No hard failures on unsupported browsers
- Users get best available performance
- Graceful degradation to software rendering

### Implementation
```typescript
// Hardware detection chain
if ('ml' in navigator) {
  return 'webnn'; // NPU acceleration
} else if ('gpu' in navigator) {
  return 'webgpu'; // GPU compute
} else if ('WebGLRenderingContext' in window) {
  return 'webgl'; // Standard graphics
} else {
  return 'cpu'; // Software rendering
}
```

---

## 5. Why Click-to-Teleport (Not WASD)

### Context
3D VoiceForge World initially used WASD keyboard controls for navigation.

### Problems with WASD
- Not intuitive for non-gamers
- Required keyboard (problematic on mobile/tablets)
- Confusing UX for recruiters/non-technical users
- Accessibility issues (motor impairments)

### Decision
**Click-to-Teleport with Raycasting**

### Rationale
- **Mobile-friendly**: Works with touch input
- **Accessibility**: Single click vs. continuous input
- **Intuitive**: Users understand "click where you want to go"
- **Professional**: Better impression for portfolio reviewers

### Implementation
- Raycaster detects clicks on tier zones
- Camera flies to selected zone (1.5s animation)
- Modal opens with zone information
- Smooth lerp with easing function

### Trade-offs
- ❌ Less "game-like" experience
- ❌ No continuous movement exploration
- ✅ Works on all input devices
- ✅ Better for professional presentation
- ✅ Easier to understand quickly

---

## 6. Why Speculation Rules API

### Context
Navigation speed affects user perception of performance.

### Decision
**Speculation Rules API for Instant Navigation**

### Rationale
- Native browser pre-rendering
- No JavaScript required (declarative)
- Instant page transitions (<100ms)
- Backed by Google Chrome team

### Implementation
```html
<script type="speculationrules">
{
  "prerender": [{
    "source": "document",
    "where": {
      "href_matches": "/*"
    },
    "eagerness": "moderate"
  }]
}
</script>
```

### Limitations
- Chrome 108+ only (progressive enhancement)
- Increased bandwidth usage (pre-loads pages)
- Memory overhead for prerendered pages

---

## 7. Why Event Sourcing (Not CRUD)

### Context
Traditional CRUD for recording state management.

### Problems with CRUD
- Lost history of changes
- Difficult to debug state changes
- No audit trail
- Race conditions in updates

### Decision
**Event Sourcing with CQRS**

### Rationale
- Complete audit trail (who did what when)
- Time-travel debugging (replay any state)
- Natural fit for async voice pipeline
- Easy to add new projections without migration

### Trade-offs
- ❌ Higher storage usage (append-only)
- ❌ Learning curve for developers
- ❌ Event schema evolution complexity
- ✅ Complete audit trail
- ✅ Time-travel debugging
- ✅ Easy to add read models
- ✅ Natural for event-driven systems

---

## 8. Why Three.js (Not Spline)

### Context
3D world visualization options.

### Alternatives
| Option | Pros | Cons |
|--------|------|------|
| **Three.js** | Full control, performance, open source | Learning curve |
| **Spline** | Easy design, no-code | Limited control, performance issues |
| **Babylon.js** | Game-focused, features | Overkill for simple scene |
| **CSS 3D** | No JS, simple | Limited capabilities |

### Decision
**Three.js with React Three Fiber**

### Rationale
- Full programmatic control over scene
- Better performance (direct WebGL/WebGPU access)
- Can optimize for specific use case
- No external tool dependencies
- Can do raycasting for interactions

### Trade-offs
- ❌ More code to write
- ❌ Steeper learning curve
- ✅ Full control
- ✅ Better performance
- ✅ Raycasting for interactions

---

## 9. Why React 19 (Not 18)

### Context
React version selection for new project.

### Decision
**React 19 (Canary)**

### Rationale
- React Compiler for automatic memoization (no useMemo needed)
- Concurrent features (Transitions, Suspense)
- Better performance out of box
- Server Actions (though not used in static export)
- Forward-looking for 2026 hiring

### Risks
- Canary version (unstable API)
- Limited ecosystem support
- Breaking changes possible

### Mitigation
- Pin exact version
- Monitor React blog for changes
- Test thoroughly before updates

---

## 10. Why Tailwind CSS (Not CSS-in-JS)

### Context
Styling approach selection.

### Alternatives
| Option | Pros | Cons |
|--------|------|------|
| **Tailwind** | Zero runtime, fast build, consistent | Utility learning curve |
| **Styled Components** | Dynamic styles, familiar | Runtime overhead |
| **CSS Modules** | Scoped, no runtime | Verbose class names |
| **Vanilla Extract** | Type-safe, zero runtime | Build complexity |

### Decision
**Tailwind CSS 4.0.8**

### Rationale
- Zero runtime CSS (no JS overhead)
- Consistent design system via config
- Faster build times (JIT compiler)
- Smaller bundle size
- Easy responsive design

### Trade-offs
- ❌ HTML class names become verbose
- ❌ Learning curve for utility classes
- ✅ Zero runtime overhead
- ✅ Consistent spacing/colors
- ✅ Smaller bundles

---

## Summary Table

| Decision | Primary Reason | Trade-off Accepted |
|----------|---------------|-------------------|
| WebLLM → HF Space | Performance | External dependency |
| Static Export | Speed | No SSR |
| Click-to-Teleport | Accessibility | Less game-like |
| Event Sourcing | Audit trail | Complexity |
| Three.js | Control | Learning curve |
| React 19 | Future-proof | Instability |
| Tailwind | Performance | Verbose classes |

---

**Document Version**: 1.0  
**Last Updated**: February 2026
