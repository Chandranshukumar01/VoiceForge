/**
 * Browser-side Emotion Detection using ONNX Runtime Web
 * Runs a quantized ConvNeXt model entirely in the browser.
 */

export interface EmotionResult {
    emotion: string;
    confidence: number;
    all_scores: Record<string, number>;
    durationMs: number;
}

const EMOTION_LABELS = [
    "angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"
];

export class BrowserEmotion {
    private session: any = null;
    private loaded = false;
    private loading = false;

    static MODEL_URL = "https://huggingface.co/trpakov/vit-face-expression/resolve/main/onnx/model_quantized.onnx";

    static isSupported(): boolean {
        return typeof window !== "undefined" && typeof WebAssembly !== "undefined";
    }

    async load(
        onProgress?: (progress: number) => void
    ): Promise<void> {
        if (this.loaded || this.loading) return;
        this.loading = true;

        try {
            const ort = await import("onnxruntime-web");

            // Fetch model with progress
            const response = await fetch(BrowserEmotion.MODEL_URL);
            const reader = response.body?.getReader();
            const contentLength = Number(response.headers.get("Content-Length") || 0);

            let receivedLength = 0;
            const chunks: Uint8Array[] = [];

            if (reader) {
                while (true) {
                    const { done, value } = await reader.read();
                    if (done) break;
                    chunks.push(value);
                    receivedLength += value.length;
                    if (contentLength > 0) {
                        onProgress?.(receivedLength / contentLength);
                    }
                }
            }

            const modelBuffer = new Uint8Array(receivedLength);
            let position = 0;
            for (const chunk of chunks) {
                modelBuffer.set(chunk, position);
                position += chunk.length;
            }

            this.session = await ort.InferenceSession.create(modelBuffer.buffer, {
                executionProviders: ["wasm"],
            });

            this.loaded = true;
        } catch (error) {
            console.error("BrowserEmotion load failed:", error);
            throw error;
        } finally {
            this.loading = false;
        }
    }

    /**
     * Detect emotion from a face image.
     * Input: ImageData, HTMLCanvasElement, or HTMLImageElement
     */
    async detect(
        imageSource: ImageData | HTMLCanvasElement | HTMLImageElement
    ): Promise<EmotionResult> {
        if (!this.session) throw new Error("Model not loaded. Call load() first.");

        const start = performance.now();
        const ort = await import("onnxruntime-web");

        // Preprocess: resize to 224x224, normalize
        const canvas = document.createElement("canvas");
        canvas.width = 224;
        canvas.height = 224;
        const ctx = canvas.getContext("2d")!;

        if (imageSource instanceof ImageData) {
            const tmpCanvas = document.createElement("canvas");
            tmpCanvas.width = imageSource.width;
            tmpCanvas.height = imageSource.height;
            tmpCanvas.getContext("2d")!.putImageData(imageSource, 0, 0);
            ctx.drawImage(tmpCanvas, 0, 0, 224, 224);
        } else {
            ctx.drawImage(imageSource, 0, 0, 224, 224);
        }

        const imgData = ctx.getImageData(0, 0, 224, 224);
        const { data } = imgData;

        // Convert to CHW float32, normalize with ImageNet means/stds
        const mean = [0.485, 0.456, 0.406];
        const std = [0.229, 0.224, 0.225];
        const float32 = new Float32Array(3 * 224 * 224);

        for (let i = 0; i < 224 * 224; i++) {
            float32[i] = (data[i * 4] / 255 - mean[0]) / std[0];                // R
            float32[224 * 224 + i] = (data[i * 4 + 1] / 255 - mean[1]) / std[1]; // G
            float32[2 * 224 * 224 + i] = (data[i * 4 + 2] / 255 - mean[2]) / std[2]; // B
        }

        const tensor = new ort.Tensor("float32", float32, [1, 3, 224, 224]);
        const results = await this.session.run({ pixel_values: tensor });

        // Softmax
        const logits = results.logits?.data as Float32Array;
        const maxLogit = Math.max(...Array.from(logits));
        const exps = Array.from(logits).map((v) => Math.exp(v - maxLogit));
        const sumExps = exps.reduce((a, b) => a + b, 0);
        const probs = exps.map((e) => e / sumExps);

        const maxIdx = probs.indexOf(Math.max(...probs));

        const all_scores: Record<string, number> = {};
        EMOTION_LABELS.forEach((label, i) => {
            all_scores[label] = Math.round(probs[i] * 10000) / 100;
        });

        return {
            emotion: EMOTION_LABELS[maxIdx],
            confidence: Math.round(probs[maxIdx] * 10000) / 100,
            all_scores,
            durationMs: Math.round(performance.now() - start),
        };
    }

    isReady(): boolean {
        return this.loaded;
    }
}
