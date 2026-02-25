'use client';

import { useState, useEffect } from 'react';

export function useHFStatus() {
  const [hfStatus, setHfStatus] = useState({ online: true, latency: 45 });

  useEffect(() => {
    const checkStatus = async () => {
      try {
        const start = performance.now();
        const hfSpaceUrl = process.env.NEXT_PUBLIC_HF_SPACE_URL || 'http://localhost:7860';
        await fetch(hfSpaceUrl + '/health', {
          method: 'HEAD',
          mode: 'no-cors'
        });
        const latency = Math.round(performance.now() - start);
        setHfStatus({ online: true, latency });
      } catch {
        setHfStatus({ online: false, latency: 0 });
      }
    };

    checkStatus();
    const interval = setInterval(checkStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  return hfStatus;
}
