"use client";

// lib/hardware/GPUDetector.ts
// Hardware-aware GPU detection for VoiceForge

export interface GPUInfo {
  vendor: string;
  renderer: string;
  tier: 0 | 1 | 2 | 3;
  fps: number;
  estimatedVRAM: number;
  supportsWebGPU: boolean;
  supportsHardwareAcceleration: boolean;
  gpu: string;
  isMobile: boolean;
}

export class GPUDetector {
  private static instance: GPUDetector;
  private gpuInfo: GPUInfo | null = null;
  
  static getInstance(): GPUDetector {
    if (!GPUDetector.instance) {
      GPUDetector.instance = new GPUDetector();
    }
    return GPUDetector.instance;
  }

  async detect(): Promise<GPUInfo> {
    if (this.gpuInfo) return this.gpuInfo;

    const detailedInfo = this.getWebGLGPUInfo();
    const tier = this.calculateTier(detailedInfo.renderer, detailedInfo.vendor);
    const supportsWebGPU = 'gpu' in navigator && !!(navigator as unknown as { gpu?: unknown }).gpu;

    this.gpuInfo = {
      ...detailedInfo,
      tier,
      fps: this.estimateFPS(tier),
      estimatedVRAM: this.estimateVRAM(detailedInfo.renderer),
      supportsWebGPU,
      supportsHardwareAcceleration: this.checkHardwareAcceleration(),
      isMobile: this.isMobileGPU(detailedInfo.renderer),
    };

    console.log('[GPU] Detected:', this.gpuInfo);
    return this.gpuInfo;
  }

  private getWebGLGPUInfo(): { vendor: string; renderer: string; gpu: string } {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    
    if (!gl) {
      return { vendor: 'software', renderer: 'software', gpu: 'Software Renderer' };
    }

    const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
    const vendor = debugInfo 
      ? gl.getParameter(debugInfo.UNMASKED_VENDOR_WEBGL) 
      : 'unknown';
    const renderer = debugInfo 
      ? gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL) 
      : 'unknown';

    return { vendor, renderer, gpu: this.parseGPUName(renderer) };
  }

  private parseGPUName(renderer: string): string {
    const lower = renderer.toLowerCase();
    
    // NVIDIA
    if (lower.includes('rtx')) {
      const match = lower.match(/rtx\s*(\d{4})/);
      return match ? `NVIDIA RTX ${match[1].toUpperCase()}` : 'NVIDIA RTX';
    }
    if (lower.includes('gtx')) {
      const match = lower.match(/gtx\s*(\d{3,4})/);
      return match ? `NVIDIA GTX ${match[1].toUpperCase()}` : 'NVIDIA GTX';
    }
    
    // AMD
    if (lower.includes('rx') || lower.includes('radeon')) {
      const match = lower.match(/rx\s*(\d{3,4})/);
      return match ? `AMD RX ${match[1].toUpperCase()}` : 'AMD Radeon';
    }
    
    // Intel
    if (lower.includes('intel')) {
      if (lower.includes('arc')) return 'Intel Arc';
      if (lower.includes('iris')) return 'Intel Iris Xe';
      if (lower.includes('uhd')) return 'Intel UHD';
      if (lower.includes('hd')) return 'Intel HD';
      return 'Intel Graphics';
    }
    
    // Apple
    if (lower.includes('apple')) {
      if (lower.includes('m3')) return 'Apple M3';
      if (lower.includes('m2')) return 'Apple M2';
      if (lower.includes('m1')) return 'Apple M1';
      return 'Apple Silicon';
    }
    
    // Mobile
    if (lower.includes('adreno')) return 'Qualcomm Adreno';
    if (lower.includes('mali')) return 'ARM Mali';
    if (lower.includes('powervr')) return 'PowerVR';
    
    return renderer.length > 30 ? renderer.substring(0, 30) + '...' : renderer;
  }

  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  private calculateTier(renderer: string, vendor: string): 0 | 1 | 2 | 3 {
    const lower = renderer.toLowerCase();
    
    // Tier 3 - High-end (RTX 3000+, RX 6000+, Apple M1+, Arc)
    if (lower.includes('rtx') && !lower.includes('2050') && !lower.includes('2060')) return 3;
    if (lower.includes('rx 6') || lower.includes('rx 7')) return 3;
    if (lower.includes('apple') && (lower.includes('m1') || lower.includes('m2') || lower.includes('m3'))) return 3;
    if (lower.includes('arc')) return 3;
    
    // Tier 2 - Mid-range (GTX 1000+, RX 5000+, Intel Iris)
    if (lower.includes('gtx') && !lower.includes('750') && !lower.includes('760')) return 2;
    if (lower.includes('rx 5')) return 2;
    if (lower.includes('iris')) return 2;
    if (lower.includes('adreno') && (lower.includes('6') || lower.includes('7'))) return 2;
    
    // Tier 1 - Low-end (Older discrete, good integrated)
    if (lower.includes('intel') && !lower.includes('hd 4') && !lower.includes('hd 5')) return 1;
    if (lower.includes('mali') && (lower.includes('g7') || lower.includes('g8'))) return 1;
    
    // Tier 0 - Software/very old hardware
    return 0;
  }

  private estimateFPS(tier: number): number {
    const fpsMap: Record<number, number> = {
      0: 15,
      1: 30,
      2: 60,
      3: 120,
    };
    return fpsMap[tier] || 30;
  }

  private estimateVRAM(renderer: string): number {
    const lower = renderer.toLowerCase();
    
    if (lower.includes('rtx 4090') || lower.includes('rtx 3090')) return 24576;
    if (lower.includes('rtx 4080') || lower.includes('rtx 4070 ti')) return 16384;
    if (lower.includes('rtx 4070') || lower.includes('rtx 3080')) return 12288;
    if (lower.includes('rtx') || lower.includes('rx 6') || lower.includes('rx 7')) return 8192;
    
    if (lower.includes('gtx 16') || lower.includes('gtx 10') || lower.includes('rx 5')) return 4096;
    if (lower.includes('apple m3')) return 24576;
    if (lower.includes('apple m2')) return 16384;
    if (lower.includes('apple m1')) return 8192;
    
    if (lower.includes('intel') && lower.includes('arc')) return 4096;
    if (lower.includes('iris')) return 2048;
    if (lower.includes('intel')) return 1024;
    
    if (lower.includes('adreno')) return 2048;
    if (lower.includes('mali')) return 1536;
    
    return 512;
  }

  private checkHardwareAcceleration(): boolean {
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    if (!ctx) return false;
    
    return 'filter' in ctx && 'imageSmoothingQuality' in ctx;
  }

  private isMobileGPU(renderer: string): boolean {
    const lower = renderer.toLowerCase();
    return lower.includes('adreno') || lower.includes('mali') || lower.includes('powervr') || lower.includes('apple');
  }

  getRecommendedAudioQuality(): 'low' | 'medium' | 'high' | 'ultra' {
    if (!this.gpuInfo) return 'medium';
    
    const { tier, fps, estimatedVRAM } = this.gpuInfo;
    
    if (tier === 3 && fps >= 60 && estimatedVRAM >= 4096) return 'ultra';
    if (tier >= 2 && fps >= 30 && estimatedVRAM >= 2048) return 'high';
    if (tier >= 1 && fps >= 15) return 'medium';
    return 'low';
  }

  getProfile(): GPUInfo | null {
    return this.gpuInfo;
  }
}
