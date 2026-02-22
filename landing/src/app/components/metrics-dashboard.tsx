'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { logger } from '@/lib/logger-client';

interface Metrics {
  fps: number;
  webgpu: boolean;
  webnn: boolean;
  particles: number;
  latency: number;
  memory: number;
  ttfb: number;
  inp: number;
  cls: number;
  hfLatency: number;
  speculationRules: boolean;
}

export function MetricsDashboard() {
  const [metrics, setMetrics] = useState<Metrics>({
    fps: 0,
    webgpu: false,
    webnn: false,
    particles: 0,
    latency: 0,
    memory: 0,
    ttfb: 0,
    inp: 0,
    cls: 0,
    hfLatency: 0,
    speculationRules: false,
  });
  const [visible, setVisible] = useState(true);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;
    let clsObserver: PerformanceObserver | null = null;
    let eventObserver: PerformanceObserver | null = null;
    let hfInterval: NodeJS.Timeout | null = null;
    let memoryInterval: NodeJS.Timeout | null = null;
    let loadingTimeout: NodeJS.Timeout | null = null;
    let rafId: number | null = null;
    let hfAbortController: AbortController | null = null;
    
    // Check WebGPU with better error handling
    const checkWebGPU = async () => {
      try {
        if (!navigator.gpu) {
          if (isMounted) setMetrics(m => ({ ...m, webgpu: false }));
          return;
        }
        const adapter = await navigator.gpu.requestAdapter();
        if (isMounted) setMetrics(m => ({ ...m, webgpu: !!adapter }));
      } catch {
        if (isMounted) setMetrics(m => ({ ...m, webgpu: false }));
      }
    };
    checkWebGPU();

    // Check WebNN with better error handling
    const checkWebNN = async () => {
      try {
        const webnn = navigator.ml;
        if (isMounted) setMetrics(m => ({ ...m, webnn: !!webnn }));
      } catch {
        if (isMounted) setMetrics(m => ({ ...m, webnn: false }));
      }
    };
    checkWebNN();

    // Check Speculation Rules support
    const checkSpeculationRules = () => {
      if (!isMounted) return;
      const supportsSpeculation = 'speculationRules' in document;
      setMetrics(m => ({ ...m, speculationRules: supportsSpeculation }));
    };
    checkSpeculationRules();

    // Measure TTFB
    const measureTTFB = () => {
      if (!isMounted) return;
      try {
        const navEntry = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming;
        if (navEntry && navEntry.responseStart > 0) {
          const ttfb = navEntry.responseStart - navEntry.startTime;
          if (isMounted && ttfb > 0) {
            setMetrics(m => ({ ...m, ttfb: Math.round(ttfb) }));
          }
        } else {
          // Fallback: use timing API if available
          const timing = performance.timing;
          if (timing && timing.responseStart > 0 && timing.navigationStart > 0) {
            const ttfb = timing.responseStart - timing.navigationStart;
            if (isMounted && ttfb > 0) {
              setMetrics(m => ({ ...m, ttfb: Math.round(ttfb) }));
            }
          }
        }
      } catch (error) {
        logger.warn('TTFB measurement failed', { error, component: 'MetricsDashboard' });
      }
    };
    measureTTFB();

    // Measure CLS
    let clsValue = 0;
    try {
      clsObserver = new PerformanceObserver((list) => {
        if (!isMounted) return;
        for (const entry of list.getEntries()) {
          const e = entry as PerformanceEntry & { hadRecentInput?: boolean; value?: number };
          if (!e.hadRecentInput) {
            clsValue += e.value ?? 0;
          }
        }
        if (isMounted) {
          setMetrics(m => ({ ...m, cls: Math.round(clsValue * 1000) / 1000 }));
        }
      });
      clsObserver.observe({ entryTypes: ['layout-shift'] as any });
    } catch (error) {
      logger.warn('CLS observer not supported', { error, component: 'MetricsDashboard' });
    }

    // Check HF Space latency - use no-cors HEAD request with AbortController
    const checkHFLatency = async () => {
      if (!isMounted) return;
      
      // Cancel previous request if still pending
      if (hfAbortController) {
        hfAbortController.abort();
      }
      
      hfAbortController = new AbortController();
      
      try {
        const start = performance.now();
        // Use no-cors mode which doesn't require preflight
        await fetch('https://lordofgaming-voiceforge-demo.hf.space/', {
          method: 'HEAD',
          mode: 'no-cors',
          cache: 'no-store',
          signal: hfAbortController.signal,
        });
        const latency = Math.round(performance.now() - start);
        if (isMounted) setMetrics(m => ({ ...m, hfLatency: latency }));
      } catch (error) {
        if (error instanceof Error && error.name === 'AbortError') {
          // Request was cancelled, ignore
          return;
        }
        if (isMounted) setMetrics(m => ({ ...m, hfLatency: 0 }));
      }
    };
    checkHFLatency();
    hfInterval = setInterval(checkHFLatency, 30000);

    // Mark loading complete after initial checks
    loadingTimeout = setTimeout(() => {
      if (isMounted) setIsLoading(false);
    }, 500);

    // FPS measurement - start immediately
    let frameCount = 0;
    let lastTime = performance.now();
    
    const updateFPS = () => {
      if (!isMounted) return;
      
      const now = performance.now();
      frameCount++;
      
      if (now - lastTime >= 1000) {
        if (isMounted) {
          setMetrics(m => ({ ...m, fps: frameCount }));
        }
        frameCount = 0;
        lastTime = now;
      }
      
      if (isMounted) {
        rafId = requestAnimationFrame(updateFPS);
      }
    };
    
    // Start FPS measurement immediately
    rafId = requestAnimationFrame(updateFPS);

    const updateMemory = () => {
      if (!isMounted) return;
      try {
        if ('memory' in performance) {
          const mem = performance.memory;
          if (mem && mem.usedJSHeapSize) {
            if (isMounted) {
              setMetrics(m => ({
                ...m,
                memory: Math.round(mem.usedJSHeapSize / 1024 / 1024),
              }));
            }
          }
        }
      } catch (error) {
        logger.warn('Memory measurement failed', { error, component: 'MetricsDashboard' });
      }
    };
    updateMemory(); // Initial call
    memoryInterval = setInterval(updateMemory, 2000);

    // INP Measurement (using Event Timing API if available)
    if ('PerformanceEventTiming' in window) {
      try {
        eventObserver = new PerformanceObserver((list) => {
          if (!isMounted) return;
          for (const entry of list.getEntries()) {
            const e = entry as PerformanceEntry & { interactionId?: number };
            if (e.interactionId && entry.duration > 0) {
              if (isMounted) {
                setMetrics(m => ({ ...m, inp: Math.round(entry.duration) }));
              }
            }
          }
        });
        eventObserver.observe({ entryTypes: ['event'] as any, buffered: true });
      } catch (error) {
        logger.warn('Event Timing API not supported', { error, component: 'MetricsDashboard' });
      }
    }

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === '`') setVisible(v => !v);
    };
    window.addEventListener('keydown', handleKeyDown);

    return () => {
      isMounted = false;
      
      // Clear all intervals
      if (hfInterval) clearInterval(hfInterval);
      if (memoryInterval) clearInterval(memoryInterval);
      
      // Clear timeout
      if (loadingTimeout) clearTimeout(loadingTimeout);
      
      // Cancel animation frame
      if (rafId !== null) cancelAnimationFrame(rafId);
      
      // Abort pending fetch requests
      if (hfAbortController) {
        hfAbortController.abort();
      }
      
      // Disconnect observers
      if (clsObserver) {
        clsObserver.disconnect();
      }
      if (eventObserver) {
        eventObserver.disconnect();
      }
      
      // Remove event listener
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, []);

  if (!visible) return (
    <button 
      onClick={() => setVisible(true)}
      className="fixed bottom-4 right-4 z-50 w-8 h-8 bg-slate-800 rounded-full flex items-center justify-center text-slate-400 hover:text-white text-xs"
    >
      `
    </button>
  );

  if (isLoading) return (
    <motion.div
      initial={{ opacity: 0, x: 300 }}
      animate={{ opacity: 1, x: 0 }}
      className="fixed top-4 right-4 z-50 w-64 bg-slate-900/90 backdrop-blur border border-slate-700 rounded-xl p-4 font-mono text-xs"
    >
      <div className="flex justify-between items-center mb-3">
        <span className="text-slate-400">VoiceForge Metrics</span>
        <button 
          onClick={() => setVisible(false)}
          className="text-slate-500 hover:text-white"
        >
          ×
        </button>
      </div>
      <div className="text-slate-500 text-center py-4">Initializing...</div>
    </motion.div>
  );

  return (
    <motion.div
      initial={{ opacity: 0, x: 300 }}
      animate={{ opacity: 1, x: 0 }}
      className="fixed top-4 right-4 z-50 w-64 bg-slate-900/90 backdrop-blur border border-slate-700 rounded-xl p-4 font-mono text-xs"
    >
      <div className="flex justify-between items-center mb-3">
        <span className="text-slate-400">VoiceForge Metrics</span>
        <button 
          onClick={() => setVisible(false)}
          className="text-slate-500 hover:text-white"
        >
          ×
        </button>
      </div>
      
      <MetricRow label="FPS" value={metrics.fps} color={metrics.fps > 55 ? 'green' : metrics.fps > 30 ? 'yellow' : 'red'} />
      <MetricRow label="WebGPU" value={metrics.webgpu ? 'Active' : 'Off'} color={metrics.webgpu ? 'green' : 'yellow'} />
      <MetricRow label="WebNN" value={metrics.webnn ? 'Active' : 'Off'} color={metrics.webnn ? 'green' : 'yellow'} />
      <MetricRow label="Speculation" value={metrics.speculationRules ? 'On' : 'Off'} color={metrics.speculationRules ? 'green' : 'yellow'} />
      <MetricRow label="TTFB" value={`${metrics.ttfb}ms`} color={metrics.ttfb < 200 ? 'green' : metrics.ttfb < 500 ? 'yellow' : 'red'} />
      <MetricRow label="INP" value={`${metrics.inp}ms`} color={metrics.inp < 200 ? 'green' : metrics.inp < 500 ? 'yellow' : 'red'} />
      <MetricRow label="CLS" value={metrics.cls.toFixed(3)} color={metrics.cls < 0.1 ? 'green' : metrics.cls < 0.25 ? 'yellow' : 'red'} />
      <MetricRow label="HF Latency" value={`${metrics.hfLatency}ms`} color={metrics.hfLatency < 100 ? 'green' : metrics.hfLatency < 300 ? 'yellow' : 'red'} />
      <MetricRow label="Memory" value={`${metrics.memory}MB`} color={metrics.memory > 500 ? 'yellow' : 'green'} />
      
      <div className="mt-3 pt-3 border-t border-slate-800 text-slate-500">
        Press ` to toggle
      </div>
    </motion.div>
  );
}

function MetricRow({ label, value, color }: { label: string, value: string | number, color: string }) {
  const colors: Record<string, string> = {
    green: 'text-green-400',
    yellow: 'text-yellow-400',
    red: 'text-red-400',
    blue: 'text-blue-400',
  };
  
  return (
    <div className="flex justify-between py-1">
      <span className="text-slate-500">{label}</span>
      <span className={colors[color]}>{value}</span>
    </div>
  );
}
