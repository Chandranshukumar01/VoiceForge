"use client";

// lib/hardware/HardwareProfile.ts
// Unified hardware profile manager

import { GPUDetector, GPUInfo } from './GPUDetector';
import { SystemDetector, SystemProfile } from './SystemDetector';

export interface CompleteHardwareProfile {
  gpu: GPUInfo;
  system: SystemProfile;
  timestamp: number;
  qualityTier: 'low' | 'medium' | 'high' | 'ultra';
  maxConcurrentWorkers: number;
  audioBufferSize: number;
  recommendedSampleRate: number;
  enableAdvancedFeatures: boolean;
  thermalThrottlingDetected: boolean;
}

export class HardwareProfileManager {
  private static instance: HardwareProfileManager;
  private profile: CompleteHardwareProfile | null = null;

  static getInstance(): HardwareProfileManager {
    if (!HardwareProfileManager.instance) {
      HardwareProfileManager.instance = new HardwareProfileManager();
    }
    return HardwareProfileManager.instance;
  }

  async initialize(): Promise<CompleteHardwareProfile> {
    if (this.profile) return this.profile;

    const [gpu, system] = await Promise.all([
      GPUDetector.getInstance().detect(),
      new SystemDetector().detect()
    ]);

    this.profile = this.createProfile(gpu, system);
    
    console.log('[Hardware] Profile created:', this.profile);
    return this.profile;
  }

  private createProfile(gpu: GPUInfo, system: SystemProfile): CompleteHardwareProfile {
    const stressScore = new SystemDetector().calculateStressScore(system);
    const qualityTier = this.determineQualityTier(gpu, system, stressScore);
    
    return {
      gpu,
      system,
      timestamp: Date.now(),
      qualityTier,
      maxConcurrentWorkers: this.calculateWorkers(system, qualityTier),
      audioBufferSize: this.calculateBufferSize(qualityTier),
      recommendedSampleRate: qualityTier === 'ultra' ? 48000 : 44100,
      enableAdvancedFeatures: qualityTier === 'high' || qualityTier === 'ultra',
      thermalThrottlingDetected: stressScore > 60
    };
  }

  private determineQualityTier(
    gpu: GPUInfo, 
    system: SystemProfile, 
    stressScore: number
  ): 'low' | 'medium' | 'high' | 'ultra' {
    
    if (stressScore > 70) return 'low';
    if (stressScore > 40) return 'medium';

    const baseTier = GPUDetector.getInstance().getRecommendedAudioQuality();
    
    if (system.deviceMemory < 4 && baseTier === 'ultra') return 'high';
    if (system.deviceMemory < 4 && baseTier === 'high') return 'medium';
    if (system.deviceMemory < 2) return 'low';

    return baseTier;
  }

  private calculateWorkers(system: SystemProfile, tier: string): number {
    const availableCores = Math.max(1, system.hardwareConcurrency - 2);
    
    const tierMultiplier: Record<string, number> = {
      low: 0.25,
      medium: 0.5,
      high: 0.75,
      ultra: 1.0
    };

    return Math.max(1, Math.floor(availableCores * (tierMultiplier[tier] || 0.5)));
  }

  private calculateBufferSize(tier: string): number {
    switch (tier) {
      case 'ultra': return 512;
      case 'high': return 1024;
      case 'medium': return 2048;
      case 'low': return 4096;
      default: return 2048;
    }
  }

  getProfile(): CompleteHardwareProfile | null {
    return this.profile;
  }

  adaptQuality(realtimeFPS: number): void {
    if (!this.profile) return;
    
    if (realtimeFPS < 30 && this.profile.qualityTier !== 'low') {
      console.warn(`[Hardware] FPS dropped to ${realtimeFPS}, downgrading quality`);
      this.profile.qualityTier = this.downgradeTier(this.profile.qualityTier);
      this.profile.audioBufferSize = this.calculateBufferSize(this.profile.qualityTier);
    }
  }

  private downgradeTier(current: string): 'low' | 'medium' | 'high' | 'ultra' {
    const tiers: ('low' | 'medium' | 'high' | 'ultra')[] = ['ultra', 'high', 'medium', 'low'];
    const idx = tiers.indexOf(current as 'low' | 'medium' | 'high' | 'ultra');
    return tiers[Math.min(idx + 1, tiers.length - 1)];
  }

  destroy() {
    this.profile = null;
  }
}
