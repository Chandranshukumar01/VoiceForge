// Tier zone configurations
export const TIER_CONFIG = {
  LARGE: {
    position: [-8, 0, -5] as [number, number, number],
    title: 'Tier 1: GPU Powerhouse',
    color: '#10b981',
    icon: '🚀',
    subtitle: 'Local GPU Deployment'
  },
  SMALL: {
    position: [0, 0, -10] as [number, number, number],
    title: 'Tier 2: HF Space Demo',
    color: '#f59e0b',
    icon: '☁️',
    subtitle: 'Hugging Face Space Cloud'
  },
  LITE: {
    position: [8, 0, -5] as [number, number, number],
    title: 'Tier 3: Browser ML',
    color: '#8b5cf6',
    icon: '🧠',
    subtitle: 'Client-Side AI Inference'
  },
} as const;

export type TierType = keyof typeof TIER_CONFIG;

export const TIER_FEATURES: Record<TierType, string[]> = {
  LARGE: [
    'Whisper Large v3 model',
    'Ollama Voice Agent (Llama 3.2)',
    '0.73s inference latency',
    '209 tests passing',
  ],
  SMALL: [
    'Live HF Space deployment',
    'Try voice demo instantly',
    'Real-time transcription + emotion',
    'Low latency cloud inference',
  ],
  LITE: [
    'WebGPU + Transformers.js',
    'Whisper Tiny in-browser',
    'WebLLM local chat',
    'Zero server dependency',
  ],
};
