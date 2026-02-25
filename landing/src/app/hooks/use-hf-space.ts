'use client';

import { useState, useEffect, useCallback } from 'react';
import { Client } from '@gradio/client';
import { hashBlob } from '@/lib/hash';
import { useTransparency, TransparentAlerts } from '../components/TransparencyNotifications';

const HF_SPACE_URL = process.env.NEXT_PUBLIC_HF_SPACE_URL || 'http://localhost:7860';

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
  const { notify } = useTransparency();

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
      // 1. Hash the audio
      onProgress?.('checking cache');
      const audioHash = await hashBlob(audioBlob);

      // 2. Check Edge Cache eagerly via proxy.ts intercept
      try {
        const cacheCheck = await fetch('/api/transcribe', {
          method: 'POST',
          headers: { 'X-Audio-Hash': audioHash }
        });

        if (cacheCheck.ok && cacheCheck.headers.get('X-Cache') === 'HIT') {
          const cachedResult = await cacheCheck.json();
          notify({
            type: 'info',
            title: '⚡ Edge Cache HIT',
            message: 'Identical request found on Vercel Edge. Returning results instantly (0ms latency).',
            duration: 3000
          });
          onProgress?.('complete');
          return cachedResult as VoiceProcessingResult;
        }
      } catch (cacheErr) {
        console.warn("Edge cache check failed, falling back to HF Space", cacheErr);
      }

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

      // We assume TTS might be attached if emotion was detected and TTS was enabled
      // The demo API returns [transcription, debug_info, tts_url (optional)]
      let ttsUrl = "";
      const hfData = response?.data as any[] | undefined;
      if (hfData && hfData.length >= 3 && hfData[2]) {
        ttsUrl = hfData[2] as string;
      }

      let finalTtsBlobUrl = undefined;

      // If HF Space returned TTS audio, let's persist it to Vercel Blob for Edge Caching
      if (ttsUrl) {
        onProgress?.('caching audio');
        try {
          // Fetch from HF Space
          const hfAudioRes = await fetch(ttsUrl);
          const ttsBlob = await hfAudioRes.blob();

          // Upload to our Vercel Blob via API
          const formData = new FormData();
          formData.append('audio', ttsBlob);
          formData.append('filename', `stt-${audioHash}`);

          const blobUploadRes = await fetch('/api/save-tts', {
            method: 'POST',
            body: formData
          });

          if (blobUploadRes.ok) {
            const { url } = await blobUploadRes.json();
            finalTtsBlobUrl = url;
            debugInfo += ' | TTS Persisted to Edge Blob';
            notify({
              type: 'info',
              title: '💾 Audio Cached',
              message: 'Generated TTS audio has been persisted to Vercel Blob for faster future retrieval.',
              duration: 3000
            });
          }
        } catch (e) {
          console.warn("Failed to persist TTS to Vercel Blob:", e);
        }
      }

      const finalResult: VoiceProcessingResult = {
        transcription: transcriptionText,
        emotion: 'neutral',
        emotion_scores: {},
        tts_url: finalTtsBlobUrl,
        debug_info: debugInfo
      };

      // 3. Save to Edge Cache for future identical requests
      try {
        await fetch('/api/cache-result', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ hash: audioHash, result: finalResult })
        });
      } catch (saveErr) {
        console.warn("Failed to save to Edge cache", saveErr);
      }

      return finalResult;
    } catch (err) {
      console.error(err);
      const errorMessage = err instanceof Error ? err.message : 'Failed to connect to Hugging Face Space. It might be waking up.';
      setError(errorMessage);

      if (errorMessage.includes('timeout') || errorMessage.includes('404')) {
        notify(TransparentAlerts.cloudAsleep);
      } else {
        notify(TransparentAlerts.apiFallback);
      }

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
