'use client';

import { useCallback } from 'react';
import { TierType } from '../utils/tier-config';

export function usePredictivePreload() {
  const preloadTier = useCallback((tier: TierType) => {
    // Dynamic import on hover (before click)
    import(`../zones/tier-${tier.toLowerCase()}-zone`);
  }, []);

  const preloadAllTiers = useCallback(() => {
    // Preload all tiers after initial paint
    const preloads = [
      () => import('../zones/tier-large-zone').then(m => m.default),
      () => import('../zones/tier-small-zone').then(m => m.default),
      () => import('../zones/tier-lite-zone').then(m => m.default),
    ];
    
    preloads.forEach((fn, i) => {
      setTimeout(fn, i * 200);
    });
  }, []);

  return { preloadTier, preloadAllTiers };
}
