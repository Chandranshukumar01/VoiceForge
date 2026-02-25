'use client';

import { useState, useCallback, useRef } from 'react';
import { env } from '@huggingface/transformers';
import { useTransparency } from '../components/TransparencyNotifications';

// Disable local models loading to force downloading Xenova's ONNX models
env.allowLocalModels = false;
env.useBrowserCache = true;

export function useLocalSTT() {
    const [isReady, setIsReady] = useState(false);
    const [isProcessing, setIsProcessing] = useState(false);
    const [progress, setProgress] = useState(0);
    const { notify } = useTransparency();

    // We use any because Pipeline types can be complex and we don't want to break build
    const pipelineRef = useRef<any>(null);

    const initModel = useCallback(async () => {
        if (pipelineRef.current) return;

        try {
            const { pipeline } = await import('@huggingface/transformers');

            // Load whisper-tiny.en which is around 39MB (much smaller than base)
            notify({
                type: 'info',
                title: '📥 Loading Browser ML',
                message: 'Downloading Whisper Tiny ONNX model (39MB) to your browser cache for offline transcription.',
                duration: 5000
            });

            pipelineRef.current = await pipeline(
                'automatic-speech-recognition',
                'Xenova/whisper-tiny.en',
                {
                    progress_callback: (info: any) => {
                        if (info.status === 'progress' && info.progress) {
                            setProgress(info.progress);
                        } else if (info.status === 'ready') {
                            setIsReady(true);
                        }
                    }
                }
            );
            setIsReady(true);
            notify({
                type: 'info',
                title: '✅ Browser ML Ready',
                message: 'Whisper Tiny is now resident in your browser. All future STT tasks will run locally with 0ms network latency.',
                duration: 5000
            });
        } catch (e) {
            console.error("Failed to load local STT model:", e);
        }
    }, []);

    const processLocalVoice = useCallback(async (audioBlob: Blob): Promise<string | null> => {
        if (!pipelineRef.current) {
            await initModel();
        }

        setIsProcessing(true);

        try {
            // 1. Convert Blob to AudioBuffer
            const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)({
                sampleRate: 16000 // Whisper expects 16kHz
            });

            const arrayBuffer = await audioBlob.arrayBuffer();
            const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);

            // 2. Extract raw float32 channel data
            const audioData = audioBuffer.getChannelData(0);

            // 3. Run inference
            const result = await pipelineRef.current(audioData, {
                chunk_length_s: 30,
                stride_length_s: 5,
                language: 'english',
                task: 'transcribe'
            });

            return result.text.trim();
        } catch (e) {
            console.error("Local processing error", e);
            return null;
        } finally {
            setIsProcessing(false);
        }
    }, [initModel]);

    return {
        isReady,
        isProcessing,
        progress,
        initModel,
        processLocalVoice
    };
}
