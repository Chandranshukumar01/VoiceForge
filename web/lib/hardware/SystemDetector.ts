"use client";

// lib/hardware/SystemDetector.ts
// System memory, CPU, and battery detection

export interface SystemProfile {
  deviceMemory: number;
  hardwareConcurrency: number;
  batteryLevel: number | null;
  isCharging: boolean | null;
  connectionType: string;
  downlink: number;
  rtt: number;
}

export class SystemDetector {
  async detect(): Promise<SystemProfile> {
    const [
      deviceMemory,
      hardwareConcurrency,
      batteryInfo,
      networkInfo
    ] = await Promise.all([
      this.getDeviceMemory(),
      this.getHardwareConcurrency(),
      this.getBatteryInfo(),
      this.getNetworkInfo()
    ]);

    return {
      deviceMemory,
      hardwareConcurrency,
      ...batteryInfo,
      ...networkInfo
    };
  }

  private getDeviceMemory(): number {
    return (navigator as unknown as { deviceMemory?: number }).deviceMemory || 4;
  }

  private getHardwareConcurrency(): number {
    return navigator.hardwareConcurrency || 4;
  }

  private async getBatteryInfo(): Promise<{ batteryLevel: number | null; isCharging: boolean | null }> {
    try {
      const battery = await (navigator as unknown as { getBattery: () => Promise<{ level: number; charging: boolean }> }).getBattery();
      return {
        batteryLevel: battery.level,
        isCharging: battery.charging
      };
    } catch {
      return { batteryLevel: null, isCharging: null };
    }
  }

  private getNetworkInfo(): { connectionType: string; downlink: number; rtt: number } {
    const nav = navigator as unknown as { connection?: unknown; mozConnection?: unknown; webkitConnection?: unknown };
    const conn = nav.connection || nav.mozConnection || nav.webkitConnection;
    
    if (!conn) {
      return { connectionType: 'unknown', downlink: 10, rtt: 50 };
    }

    const c = conn as { effectiveType?: string; downlink?: number; rtt?: number };
    return {
      connectionType: c.effectiveType || '4g',
      downlink: c.downlink || 10,
      rtt: c.rtt || 50
    };
  }

  calculateStressScore(profile: SystemProfile): number {
    let score = 0;
    
    if (profile.deviceMemory <= 2) score += 30;
    else if (profile.deviceMemory <= 4) score += 15;
    
    if (profile.hardwareConcurrency <= 2) score += 25;
    else if (profile.hardwareConcurrency <= 4) score += 10;
    
    if (profile.batteryLevel !== null && profile.batteryLevel < 0.2 && !profile.isCharging) {
      score += 20;
    }
    
    return Math.min(score, 100);
  }
}
