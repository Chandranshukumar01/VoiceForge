/**
 * IntelligentLLM Router
 * 3-layer architecture: Browser (WebLLM) → Free APIs → Local Ollama
 * Privacy-first: sensitive data never leaves the browser.
 */

import { BrowserLLM, ChatMessage } from "./browser-llm";

type LLMLayer = "browser" | "api" | "ollama";

interface RouterConfig {
    browserModelId?: string;
    apiEndpoint?: string;    // e.g. "/api/v1/llm/chat"
    ollamaUrl?: string;       // e.g. "http://localhost:11434"
    preferPrivacy?: boolean;
}

interface RouteResult {
    content: string;
    layer: LLMLayer;
    latencyMs: number;
}

export class IntelligentLLMRouter {
    private browserLLM: BrowserLLM | null = null;
    private config: RouterConfig;

    constructor(config: RouterConfig = {}) {
        this.config = {
            apiEndpoint: "/api/v1/llm/chat",
            ollamaUrl: "http://localhost:11434",
            preferPrivacy: true,
            ...config,
        };

        if (config.browserModelId && BrowserLLM.isSupported()) {
            this.browserLLM = new BrowserLLM({ modelId: config.browserModelId });
        }
    }

    /**
     * Determine the best layer based on:
     * 1. Privacy requirements (sensitive = always browser)
     * 2. Model readiness (is WebLLM loaded?)
     * 3. Complexity (long context = API/Ollama)
     * 4. Connectivity (offline = browser only)
     */
    private selectLayer(messages: ChatMessage[], isSensitive: boolean): LLMLayer {
        // Rule 1: Sensitive data stays local
        if (isSensitive && this.browserLLM?.isReady()) return "browser";

        // Rule 2: Prefer browser if ready and privacy mode
        if (this.config.preferPrivacy && this.browserLLM?.isReady()) return "browser";

        // Rule 3: Offline detection
        if (typeof navigator !== "undefined" && !navigator.onLine) {
            return this.browserLLM?.isReady() ? "browser" : "ollama";
        }

        // Rule 4: Long context → API (browser models have limited context)
        const totalTokensEstimate = messages.reduce((sum, m) => sum + m.content.length / 4, 0);
        if (totalTokensEstimate > 2000 && !isSensitive) return "api";

        // Rule 5: Browser if loaded, else API
        if (this.browserLLM?.isReady()) return "browser";
        return "api";
    }

    private async chatBrowser(messages: ChatMessage[]): Promise<string> {
        if (!this.browserLLM) throw new Error("Browser LLM not initialized");
        return this.browserLLM.chat(messages);
    }

    private async chatAPI(messages: ChatMessage[]): Promise<string> {
        const res = await fetch(this.config.apiEndpoint!, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ messages }),
        });
        if (!res.ok) throw new Error(`API error: ${res.status}`);
        const data = await res.json();
        return data.content || data.choices?.[0]?.message?.content || "";
    }

    private async chatOllama(messages: ChatMessage[]): Promise<string> {
        const res = await fetch(`${this.config.ollamaUrl}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                model: "llama3.2:3b",
                messages,
                stream: false,
            }),
        });
        if (!res.ok) throw new Error(`Ollama error: ${res.status}`);
        const data = await res.json();
        return data.message?.content || "";
    }

    /**
     * Route a chat request to the best available layer with automatic fallback.
     */
    async chat(
        messages: ChatMessage[],
        options: { sensitive?: boolean } = {}
    ): Promise<RouteResult> {
        const isSensitive = options.sensitive ?? false;
        const preferredLayer = this.selectLayer(messages, isSensitive);

        // Ordered fallback chain
        const fallbackOrder: LLMLayer[] =
            isSensitive
                ? ["browser", "ollama"]       // Never send sensitive to cloud API
                : [preferredLayer, "api", "browser", "ollama"];

        // Deduplicate while preserving order
        const layers = [...new Set(fallbackOrder)];

        for (const layer of layers) {
            const start = performance.now();
            try {
                let content: string;
                switch (layer) {
                    case "browser":
                        content = await this.chatBrowser(messages);
                        break;
                    case "api":
                        content = await this.chatAPI(messages);
                        break;
                    case "ollama":
                        content = await this.chatOllama(messages);
                        break;
                }
                return {
                    content,
                    layer,
                    latencyMs: Math.round(performance.now() - start),
                };
            } catch (err) {
                console.warn(`[IntelligentLLM] ${layer} failed, trying next:`, err);
                continue;
            }
        }

        throw new Error("All LLM layers failed");
    }

    async loadBrowserModel(
        onProgress?: (p: { text: string; progress: number }) => void
    ): Promise<void> {
        if (!this.browserLLM) {
            throw new Error("WebGPU not supported or no model configured");
        }
        await this.browserLLM.load(onProgress);
    }

    getStatus(): Record<LLMLayer, boolean> {
        return {
            browser: this.browserLLM?.isReady() ?? false,
            api: typeof window !== "undefined" && navigator.onLine,
            ollama: false, // Can't know without pinging
        };
    }
}
