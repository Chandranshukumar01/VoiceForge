'use client';

import { useCallback, useEffect, useState } from 'react';

interface HapticPatterns {
  tap: number | number[];
  doubleTap: number | number[];
  success: number | number[];
  error: number | number[];
  thinking: number | number[];
  heartbeat: number | number[];
  engine: number | number[];
  collision: number | number[];
}

export function useHaptics() {
  const [isSupported, setIsSupported] = useState(false);
  
  useEffect(() => {
    setIsSupported(typeof navigator !== 'undefined' && 'vibrate' in navigator);
  }, []);
  
  const patterns: HapticPatterns = {
    tap: 50,
    doubleTap: [50, 100, 50],
    success: [100, 50, 100, 50, 200],
    error: [200, 100, 200, 100, 400],
    thinking: [30, 50, 30, 50, 30, 50, 30],
    heartbeat: [100, 100, 100, 400, 100, 100, 100],
    engine: [20, 30, 20, 30, 20, 30],
    collision: [0, 100, 50, 100, 0],
  };
  
  const trigger = useCallback((pattern: number | number[]) => {
    if (!isSupported) return;
    
    try {
      navigator.vibrate(pattern);
    } catch (e) {
      // Haptic feedback not available - silently fail in production
    }
  }, [isSupported]);
  
  return {
    trigger,
    patterns,
    isSupported,
  };
}
