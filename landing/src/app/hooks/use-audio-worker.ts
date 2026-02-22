'use client';

import { useRef, useEffect, useCallback } from 'react';

interface AudioWorkerResult {
  processed: Float32Array;
  dominantFrequency: number;
  amplitude: number;
}

export function useAudioWorker() {
  const workerRef = useRef<Worker | null>(null);

  useEffect(() => {
    // Create worker from URL
    if (typeof window !== 'undefined') {
      workerRef.current = new Worker(
        new URL('/workers/audio-processor.ts', window.location.origin),
        { type: 'module' }
      );
    }

    return () => {
      workerRef.current?.terminate();
    };
  }, []);

  const processAudio = useCallback((data: Float32Array, sampleRate: number = 44100): Promise<AudioWorkerResult> => {
    return new Promise((resolve, reject) => {
      if (!workerRef.current) {
        reject(new Error('Worker not initialized'));
        return;
      }

      const handleMessage = (e: MessageEvent<AudioWorkerResult | { error: string }>) => {
        if ('error' in e.data) {
          reject(new Error(e.data.error));
        } else {
          resolve(e.data as AudioWorkerResult);
        }
        workerRef.current?.removeEventListener('message', handleMessage);
      };

      workerRef.current.addEventListener('message', handleMessage);
      
      // Transfer the buffer to avoid copying
      workerRef.current.postMessage(
        { frequencyData: data, sampleRate },
        [data.buffer]
      );
    });
  }, []);

  return { processAudio };
}
