'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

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
    fps: 60,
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

  useEffect(() => {
    // Check WebGPU
    const checkWebGPU = async () => {
      const adapter = await (navigator as any).gpu?.requestAdapter();
      setMetrics(m => ({ ...m, webgpu: !!adapter }));
    };
    checkWebGPU();

    // Check WebNN
    const checkWebNN = async () => {
      const webnn = (navigator as any).ml;
      setMetrics(m => ({ ...m, webnn: !!webnn }));
    };
    checkWebNN();

    // Check Speculation Rules support
    const checkSpeculationRules = () => {
      const supportsSpeculation = 'speculationRules' in document;
      setMetrics(m => ({ ...m, speculationRules: supportsSpeculation }));
    };
    checkSpeculationRules();

    // Measure TTFB
    const measureTTFB = () => {
      const navEntry = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming;
      if (navEntry) {
        const ttfb = navEntry.responseStart - navEntry.startTime;
        setMetrics(m => ({ ...m, ttfb: Math.round(ttfb) }));
      }
    };
    measureTTFB();

    // Measure CLS
    let clsValue = 0;
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (!(entry as any).hadRecentInput) {
          clsValue += (entry as any).value;
        }
      }
      setMetrics(m => ({ ...m, cls: Math.round(clsValue * 1000) / 1000 }));
    });
    observer.observe({ entryTypes: ['layout-shift'] as any });

    // Check HF Space latency
    const checkHFLatency = async () => {
      try {
        const start = performance.now();
        await fetch('https://lordofgaming-voiceforge-demo.hf.space/health', {
          method: 'HEAD',
          mode: 'no-cors',
        });
        const latency = Math.round(performance.now() - start);
        setMetrics(m => ({ ...m, hfLatency: latency }));
      } catch {
        setMetrics(m => ({ ...m, hfLatency: 0 }));
      }
    };
    checkHFLatency();
    const hfInterval = setInterval(checkHFLatency, 30000);

    let frameCount = 0;
    let lastTime = performance.now();
    
    const updateFPS = () => {
      const now = performance.now();
      frameCount++;
      
      if (now - lastTime >= 1000) {
        setMetrics(m => ({ ...m, fps: frameCount }));
        frameCount = 0;
        lastTime = now;
      }
      
      requestAnimationFrame(updateFPS);
    };
    updateFPS();

    const updateMemory = () => {
      if ('memory' in performance) {
        const mem = (performance as any).memory;
        setMetrics(m => ({
          ...m,
          memory: Math.round(mem.usedJSHeapSize / 1024 / 1024),
        }));
      }
    };
    const interval = setInterval(updateMemory, 2000);

    // INP Measurement (using Event Timing API if available)
    if ('PerformanceEventTiming' in window) {
      const eventObserver = new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) {
          if ((entry as any).interactionId && entry.duration > 0) {
            setMetrics(m => ({ ...m, inp: Math.round(entry.duration) }));
          }
        }
      });
      try {
        eventObserver.observe({ entryTypes: ['event'] as any, buffered: true });
      } catch {
        // Event Timing API not supported
      }
    }

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === '`') setVisible(v => !v);
    };
    window.addEventListener('keydown', handleKeyDown);

    return () => {
      clearInterval(interval);
      clearInterval(hfInterval);
      observer.disconnect();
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
