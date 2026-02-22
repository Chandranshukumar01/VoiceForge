"use client";

// hooks/useAdaptiveVoiceForge.ts
// Hardware-aware adaptive system hook

import { useEffect, useState, useCallback } from 'react';
import { HardwareProfileManager, CompleteHardwareProfile } from '@/lib/hardware/HardwareProfile';
import { PerformanceMonitor } from '@/lib/performance/PerformanceMonitor';

export interface AdaptiveState {
  profile: CompleteHardwareProfile | null;
  isReady: boolean;
  currentQuality: string;
  performanceMetrics: any;
  warnings: string[];
}

export function useAdaptiveVoiceForge() {
  const [state, setState] = useState<AdaptiveState>({
    profile: null,
    isReady: false,
    currentQuality: 'detecting',
    performanceMetrics: null,
    warnings: []
  });

  useEffect(() => {
    const initialize = async () => {
      try {
        const profile = await HardwareProfileManager.getInstance().initialize();
        
        const perfMonitor = new PerformanceMonitor();
        perfMonitor.start();
        
        perfMonitor.addEventListener('degradation', ((e: Event) => {
          const customEvent = e as CustomEvent;
          setState(prev => ({
            ...prev,
            warnings: [...prev.warnings, `Performance: ${customEvent.detail.type}`]
          }));
          HardwareProfileManager.getInstance().adaptQuality(customEvent.detail.value);
        }) as EventListener);

        setState({
          profile,
          isReady: true,
          currentQuality: profile.qualityTier,
          performanceMetrics: perfMonitor.getMetrics(),
          warnings: []
        });

      } catch (error) {
        console.error('[Adaptive] Init failed:', error);
        setState(prev => ({
          ...prev,
          isReady: true,
          currentQuality: 'medium',
          warnings: ['Hardware detection failed, using defaults']
        }));
      }
    };

    initialize();

    return () => {
      HardwareProfileManager.getInstance().destroy();
    };
  }, []);

  return {
    ...state,
    isLowEndDevice: state.profile?.qualityTier === 'low',
    supportsAdvancedFeatures: state.profile?.enableAdvancedFeatures ?? false
  };
}
