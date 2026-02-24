/**
 * WebLLM — Browser-native LLM inference using WebGPU
 * Runs Llama 3.2 3B (or smaller) entirely in the browser.
 * User chooses which model to download; nothing downloads automatically.
 */

export interface WebLLMConfig {
    modelId: string;
    onProgress?: (progress: { text: string; progress: number }) => void;
}

export interface ChatMessage {
    role: "system" | "user" | "assistant";
    content: string;
}

export class BrowserLLM {
    private engine: any = null;
    private modelId: string;
    private loaded = false;
    private loading = false;

    // Models ordered by size — user picks what fits their hardware
    static AVAILABLE_MODELS = [
        {
            id: "Llama-3.2-1B-Instruct-q4f16_1-MLC",
            name: "Llama 3.2 1B",
            size: "700 MB",
            minRamGB: 4,
            description: "Lightweight, fast on most devices",
        },
        {
            id: "Llama-3.2-3B-Instruct-q4f16_1-MLC",
            name: "Llama 3.2 3B",
            size: "1.8 GB",
            minRamGB: 8,
            description: "Best quality for in-browser inference",
        },
        {
            id: "Phi-3.5-mini-instruct-q4f16_1-MLC",
            name: "Phi 3.5 Mini",
            size: "2.2 GB",
            minRamGB: 8,
            description: "Microsoft's compact reasoning model",
        },
    ];

    constructor(config: WebLLMConfig) {
        this.modelId = config.modelId;
    }

    static isSupported(): boolean {
        return typeof navigator !== "undefined" && "gpu" in navigator;
    }

    async load(onProgress?: (p: { text: string; progress: number }) => void): Promise<void> {
        if (this.loaded || this.loading) return;
        this.loading = true;

        try {
            // Dynamic import to avoid SSR issues
            const { CreateMLCEngine } = await import("@mlc-ai/web-llm");

            this.engine = await CreateMLCEngine(this.modelId, {
                initProgressCallback: (report: any) => {
                    onProgress?.({
                        text: report.text || "Loading...",
                        progress: report.progress || 0,
                    });
                },
            });

            this.loaded = true;
        } catch (error) {
            console.error("WebLLM load failed:", error);
            throw error;
        } finally {
            this.loading = false;
        }
    }

    async chat(messages: ChatMessage[]): Promise<string> {
        if (!this.engine) throw new Error("Model not loaded. Call load() first.");

        const reply = await this.engine.chat.completions.create({
            messages,
            temperature: 0.7,
            max_tokens: 512,
        });

        return reply.choices[0]?.message?.content || "";
    }

    async *chatStream(messages: ChatMessage[]): AsyncGenerator<string> {
        if (!this.engine) throw new Error("Model not loaded. Call load() first.");

        const chunks = await this.engine.chat.completions.create({
            messages,
            temperature: 0.7,
            max_tokens: 512,
            stream: true,
        });

        for await (const chunk of chunks) {
            const delta = chunk.choices[0]?.delta?.content;
            if (delta) yield delta;
        }
    }

    isReady(): boolean {
        return this.loaded;
    }

    async unload(): Promise<void> {
        if (this.engine) {
            await this.engine.unload();
            this.engine = null;
            this.loaded = false;
        }
    }
}
