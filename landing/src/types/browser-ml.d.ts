// Type declarations for browser-only packages that are dynamically imported
// These packages are NOT installed at build time — they're loaded at runtime in the browser

declare module "@mlc-ai/web-llm" {
    export function CreateMLCEngine(
        modelId: string,
        options?: {
            initProgressCallback?: (report: { text?: string; progress?: number }) => void;
            [key: string]: any;
        }
    ): Promise<{
        chat: {
            completions: {
                create(options: {
                    messages: Array<{ role: string; content: string }>;
                    temperature?: number;
                    max_tokens?: number;
                    stream?: boolean;
                    [key: string]: any;
                }): Promise<any>;
            };
        };
        unload(): Promise<void>;
    }>;
}

declare module "@huggingface/transformers" {
    export function pipeline(
        task: string,
        model: string,
        options?: {
            dtype?: string;
            device?: string;
            revision?: string;
            progress_callback?: (progress: any) => void;
            [key: string]: any;
        }
    ): Promise<(input: any, options?: any) => Promise<any>>;

    export const env: {
        allowLocalModels: boolean;
        [key: string]: any;
    };
}

declare module "onnxruntime-web" {
    export class InferenceSession {
        static create(
            model: ArrayBuffer | string,
            options?: { executionProviders?: string[];[key: string]: any }
        ): Promise<InferenceSession>;
        run(feeds: Record<string, Tensor>): Promise<Record<string, Tensor>>;
    }

    export class Tensor {
        constructor(type: string, data: Float32Array | Int32Array, dims: number[]);
        data: Float32Array | Int32Array;
    }
}
