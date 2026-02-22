'use client';

import { useState, useEffect, useCallback } from 'react';

const DEFAULT_HF_SPACE_URL = 'https://lordofgaming-voiceforge-demo.hf.space';
const HF_SPACE_URL = typeof process.env.NEXT_PUBLIC_HF_SPACE_URL === 'string' && process.env.NEXT_PUBLIC_HF_SPACE_URL
  ? process.env.NEXT_PUBLIC_HF_SPACE_URL
  : DEFAULT_HF_SPACE_URL;

interface HFSpaceStatus {
  online: boolean;
  latency: number;
  lastChecked: Date;
}

interface VoiceProcessingResult {
  transcription: string;
  emotion: string;
  emotion_scores: Record<string, number>;
  tts_url?: string;
}

export function useHFSpace() {
  const [status, setStatus] = useState<HFSpaceStatus>({
    online: true,
    latency: 45,
    lastChecked: null as unknown as Date, // Will be set in useEffect
  });
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Set actual date on client side only (after mount)
  useEffect(() => {
    setStatus(prev => ({
      ...prev,
      lastChecked: new Date(),
    }));
  }, []);

  // Check HF Space health
  const checkHealth = useCallback(async () => {
    try {
      const start = performance.now();
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 5000);
      
      const response = await fetch(`${HF_SPACE_URL}/health`, {
        method: 'GET',
        signal: controller.signal,
        mode: 'cors',
      });
      
      clearTimeout(timeoutId);
      const latency = Math.round(performance.now() - start);
      
      setStatus({
        online: response.ok,
        latency,
        lastChecked: new Date(),
      });
      
      return response.ok;
    } catch (err) {
      setStatus({
        online: false,
        latency: 0,
        lastChecked: new Date(),
      });
      return false;
    }
  }, []);

  // Poll health every 30 seconds
  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, [checkHealth]);

  // Process voice recording
  const processVoice = useCallback(async (
    audioBlob: Blob,
    onProgress?: (stage: string) => void
  ): Promise<VoiceProcessingResult | null> => {
    setIsProcessing(true);
    setError(null);

    try {
      onProgress?.('uploading');
      
      // Create form data
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.webm');
      
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 30000);
      
      onProgress?.('transcribing');
      
      const response = await fetch(`${HF_SPACE_URL}/predict`, {
        method: 'POST',
        body: formData,
        signal: controller.signal,
        mode: 'cors',
      });
      
      clearTimeout(timeoutId);
      
      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }
      
      onProgress?.('analyzing');
      
      const result = await response.json();
      
      onProgress?.('complete');
      
      return {
        transcription: result.transcription || '',
        emotion: result.emotion || 'neutral',
        emotion_scores: result.emotion_scores || {},
        tts_url: result.tts_url,
      };
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(errorMessage);
      return null;
    } finally {
      setIsProcessing(false);
    }
  }, []);

  return {
    status,
    isProcessing,
    error,
    checkHealth,
    processVoice,
  };
}
