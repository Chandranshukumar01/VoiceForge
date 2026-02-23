'use client';

import { useState, useEffect, useCallback } from 'react';
import { Client } from '@gradio/client';

const DEFAULT_HF_SPACE_URL = 'https://chandranshukumar01-voiceforge.hf.space';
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
  debug_info?: string;
}

export function useHFSpace() {
  const [status, setStatus] = useState<HFSpaceStatus>({
    online: true,
    latency: 0,
    lastChecked: null as unknown as Date,
  });
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setStatus(prev => ({
      ...prev,
      lastChecked: new Date(),
    }));
  }, []);

  const checkHealth = useCallback(async () => {
    try {
      const start = performance.now();

      // We wrap the Client.connect in a promise race to enforce a hard timeout
      const timeoutPromise = new Promise((_, reject) =>
        setTimeout(() => reject(new Error('Connection timeout')), 8000)
      );

      const connectPromise = Client.connect(HF_SPACE_URL);
      await Promise.race([connectPromise, timeoutPromise]);

      const latency = Math.round(performance.now() - start);

      setStatus({
        online: true,
        latency,
        lastChecked: new Date(),
      });
      return true;
    } catch (err) {
      console.warn("HF Space check failed. It might be sleeping or unavailable.", err);
      setStatus({
        online: false,
        latency: 0,
        lastChecked: new Date(),
      });
      return false;
    }
  }, []);

  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 45000);
    return () => clearInterval(interval);
  }, [checkHealth]);

  const processVoice = useCallback(async (
    audioBlob: Blob,
    onProgress?: (stage: string) => void
  ): Promise<VoiceProcessingResult | null> => {
    setIsProcessing(true);
    setError(null);

    try {
      onProgress?.('connecting');
      const client = await Client.connect(HF_SPACE_URL);

      onProgress?.('uploading');

      // Gradio expects a file object
      const audioFile = new File([audioBlob], "recording.webm", { type: "audio/webm" });

      onProgress?.('analyzing');
      const response = await client.predict("/transcribe", {
        audio_file: audioFile,
      });

      onProgress?.('complete');

      // Response format from app.py: return text, f"Language: {lang} | Time: {proc_time:.2f}s"
      // Gradio client returns { data: [text, info_string] }
      let transcriptionText = "Transcription failed";
      let debugInfo = "";

      if (response && response.data && Array.isArray(response.data)) {
        transcriptionText = response.data[0] as string;
        debugInfo = response.data[1] as string;
      }

      return {
        transcription: transcriptionText,
        // The demo CPU tier doesn't support complex emotion detection natively,
        // so we hardcode a valid return here to prevent UI layer crashes.
        emotion: 'neutral',
        emotion_scores: {},
        debug_info: debugInfo
      };
    } catch (err) {
      console.error(err);
      const errorMessage = err instanceof Error ? err.message : 'Failed to connect to Hugging Face Space. It might be waking up.';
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
