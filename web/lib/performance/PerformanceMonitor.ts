"use client";

// lib/performance/PerformanceMonitor.ts
// Real-time FPS and performance monitoring

export interface PerformanceMetrics {
  fps: number;
  frameTime: number;
  droppedFrames: number;
  longTasks: number;
  timestamp: number;
}

export class PerformanceMonitor extends EventTarget {
  private running = false;
  private frameCount = 0;
  private lastTime = performance.now();
  private metrics: PerformanceMetrics = {
    fps: 60,
    frameTime: 16.67,
    droppedFrames: 0,
    longTasks: 0,
    timestamp: 0
  };

  private longTaskObserver: PerformanceObserver | null = null;
  private animationFrameId: number | null = null;
  private reportInterval: NodeJS.Timeout | null = null;

  start() {
    if (this.running) return;
    this.running = true;

    this.measureFrameRate();
    this.observeLongTasks();
    this.reportInterval = setInterval(() => this.report(), 1000);
  }

  private measureFrameRate() {
    const loop = (now: number) => {
      if (!this.running) return;
      
      this.frameCount++;
      const elapsed = now - this.lastTime;
      
      if (elapsed >= 1000) {
        this.metrics.fps = Math.round((this.frameCount * 1000) / elapsed);
        this.metrics.frameTime = elapsed / this.frameCount;
        this.frameCount = 0;
        this.lastTime = now;
        
        const expectedFrames = Math.round(elapsed / 16.67);
        this.metrics.droppedFrames = Math.max(0, expectedFrames - this.metrics.fps);
      }
      
      this.animationFrameId = requestAnimationFrame(loop);
    };
    
    this.animationFrameId = requestAnimationFrame(loop);
  }

  private observeLongTasks() {
    if (!('PerformanceObserver' in window)) return;
    
    try {
      this.longTaskObserver = new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) {
          if (entry.duration > 50) {
            this.metrics.longTasks++;
            this.dispatchEvent(new CustomEvent('longtask', {
              detail: { duration: entry.duration }
            }));
          }
        }
      });
      
      this.longTaskObserver.observe({ entryTypes: ['longtask'], buffered: true });
    } catch {
      console.warn('[Performance] Long Task API not supported');
    }
  }

  private report() {
    this.metrics.timestamp = Date.now();
    
    this.dispatchEvent(new CustomEvent('metrics', {
      detail: { ...this.metrics }
    }));

    if (this.metrics.fps < 30) {
      this.dispatchEvent(new CustomEvent('degradation', {
        detail: { type: 'low_fps', value: this.metrics.fps }
      }));
    }
    
    if (this.metrics.longTasks > 5) {
      this.dispatchEvent(new CustomEvent('degradation', {
        detail: { type: 'main_thread_blocked', value: this.metrics.longTasks }
      }));
      this.metrics.longTasks = 0;
    }
  }

  getMetrics(): PerformanceMetrics {
    return { ...this.metrics };
  }

  stop() {
    this.running = false;
    if (this.animationFrameId) cancelAnimationFrame(this.animationFrameId);
    if (this.longTaskObserver) this.longTaskObserver.disconnect();
    if (this.reportInterval) clearInterval(this.reportInterval);
  }
}
