/**
 * Browser-side STT using Transformers.js (Whisper Tiny/Base)
 * Runs entirely in the browser via WebGPU/WASM — zero server calls.
 * @huggingface/transformers is already in package.json.
 */

export interface STTResult {
    text: string;
    chunks?: Array<{ text: string; timestamp: [number, number] }>;
    language?: string;
    durationMs: number;
}

type ModelSize = "tiny" | "base";

export class BrowserSTT {
    private pipeline: any = null;
    private modelSize: ModelSize;
    private loading = false;
    private loaded = false;

    static MODELS: Record<ModelSize, { id: string; size: string; description: string }> = {
        tiny: {
            id: "onnx-community/whisper-tiny",
            size: "40 MB",
            description: "Fastest, works everywhere, good for short audio",
        },
        base: {
            id: "onnx-community/whisper-base",
            size: "75 MB",
            description: "Better accuracy, still fast on modern devices",
        },
    };

    constructor(modelSize: ModelSize = "tiny") {
        this.modelSize = modelSize;
    }

    static isSupported(): boolean {
        return typeof window !== "undefined" && typeof WebAssembly !== "undefined";
    }

    async load(
        onProgress?: (progress: { file: string; progress: number }) => void
    ): Promise<void> {
        if (this.loaded || this.loading) return;
        this.loading = true;

        try {
            const { pipeline, env } = await import("@huggingface/transformers");

            // Use WASM backend (works everywhere), WebGPU if available
            env.allowLocalModels = false;

            const modelId = BrowserSTT.MODELS[this.modelSize].id;

            this.pipeline = await pipeline("automatic-speech-recognition", modelId, {
                dtype: "q8",  // Quantized for speed
                device: "wasm",
                progress_callback: (p: any) => {
                    if (p.status === "progress" && onProgress) {
                        onProgress({ file: p.file || "", progress: p.progress || 0 });
                    }
                },
            });

            this.loaded = true;
        } catch (error) {
            console.error("BrowserSTT load failed:", error);
            throw error;
        } finally {
            this.loading = false;
        }
    }

    /**
     * Transcribe audio. Accepts:
     *  - Float32Array of raw audio samples (16kHz mono)
     *  - Blob (e.g. from MediaRecorder)
     *  - string URL to an audio file
     */
    async transcribe(
        audio: Float32Array | Blob | string
    ): Promise<STTResult> {
        if (!this.pipeline) throw new Error("Model not loaded. Call load() first.");

        const start = performance.now();

        let input: any = audio;

        // Convert Blob to ArrayBuffer then to Float32Array
        if (audio instanceof Blob) {
            const audioContext = new AudioContext({ sampleRate: 16000 });
            const arrayBuffer = await audio.arrayBuffer();
            const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
            input = audioBuffer.getChannelData(0); // Mono
            audioContext.close();
        }

        const result = await this.pipeline(input, {
            return_timestamps: true,
            chunk_length_s: 30,
            stride_length_s: 5,
        });

        return {
            text: result.text?.trim() || "",
            chunks: result.chunks,
            durationMs: Math.round(performance.now() - start),
        };
    }

    isReady(): boolean {
        return this.loaded;
    }

    getModelInfo() {
        return BrowserSTT.MODELS[this.modelSize];
    }
}
