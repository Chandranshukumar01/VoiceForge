'use client';

export class PerformanceMonitor {
  private metrics: Record<string, number[]> = {};
  
  measure(name: string, fn: () => void) {
    const start = performance.now();
    fn();
    const end = performance.now();
    
    if (!this.metrics[name]) this.metrics[name] = [];
    this.metrics[name].push(end - start);
    
    if (this.metrics[name].length > 100) this.metrics[name].shift();
  }
  
  getAverage(name: string) {
    const values = this.metrics[name];
    if (!values || values.length === 0) return 0;
    return values.reduce((a, b) => a + b, 0) / values.length;
  }
  
  report() {
    return Object.entries(this.metrics).map(([name, values]) => ({
      name,
      average: this.getAverage(name),
      min: Math.min(...values),
      max: Math.max(...values),
      count: values.length,
    }));
  }
}

export async function getRendererCapabilities() {
  const capabilities = {
    webgpu: false,
    webgl2: false,
    instancing: false,
    floatTextures: false,
    maxTextureSize: 0,
  };
  
  try {
    const adapter = await (navigator as any).gpu?.requestAdapter();
    if (adapter) {
      capabilities.webgpu = true;
    }
  } catch (e) {}
  
  const canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl2');
  if (gl) {
    capabilities.webgl2 = true;
    const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
    if (debugInfo) {
      // GPU info available in development for debugging
      // const renderer = gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL);
    }
  }
  
  return capabilities;
}

export const performanceMonitor = new PerformanceMonitor();
