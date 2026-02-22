/// <reference types="@webgpu/types" />

declare global {
  interface Navigator {
    gpu?: GPU;
    ml?: {
      createContext(_options?: unknown): Promise<unknown>;
    };
  }

  interface Performance {
    memory?: {
      usedJSHeapSize: number;
      totalJSHeapSize: number;
      jsHeapSizeLimit: number;
    };
  }

  interface PerformanceEntry {
    hadRecentInput?: boolean;
    interactionId?: number;
    value?: number;
  }

  interface Window {
    webkitAudioContext?: typeof AudioContext;
    webkitSpeechRecognition?: new () => {
      continuous: boolean;
      start(): void;
      stop(): void;
      onresult: ((event: { results: unknown }) => void) | null;
    };
  }

  interface WindowEventMap {
    confetti: CustomEvent;
  }
}

export {};
