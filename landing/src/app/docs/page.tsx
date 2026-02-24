"use client";

import { motion } from "framer-motion";
import { BookOpen, Cpu, Globe, Key, Mic, Volume2, Shield, Layers, Zap, Code, Terminal, Server } from "lucide-react";

const fadeUp = {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
    transition: { duration: 0.5 },
};

function Section({ id, title, icon: Icon, children }: { id: string; title: string; icon: any; children: React.ReactNode }) {
    return (
        <motion.section id={id} className="mb-16 scroll-mt-8" {...fadeUp}>
            <div className="flex items-center gap-3 mb-6 pb-4 border-b border-slate-800">
                <div className="p-2 rounded-lg bg-cyan-950/50 text-cyan-400">
                    <Icon className="w-5 h-5" />
                </div>
                <h2 className="text-2xl font-bold text-white">{title}</h2>
            </div>
            <div className="prose prose-invert prose-slate max-w-none prose-pre:bg-slate-900 prose-pre:border prose-pre:border-slate-800">
                {children}
            </div>
        </motion.section>
    );
}

function CodeBlock({ children, lang = "bash" }: { children: string; lang?: string }) {
    return (
        <pre className="bg-slate-900 border border-slate-800 rounded-xl p-4 overflow-x-auto text-sm">
            <code className="text-slate-300">{children}</code>
        </pre>
    );
}

export default function DocsPage() {
    return (
        <div className="max-w-4xl">
            <motion.div {...fadeUp} className="mb-12">
                <h1 className="text-4xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent mb-4">
                    VoiceForge Documentation
                </h1>
                <p className="text-lg text-slate-400">
                    AI-powered speech platform. Local-first, privacy-centric, zero API costs.
                </p>
            </motion.div>

            <Section id="getting-started" title="Getting Started" icon={Terminal}>
                <h3 className="text-lg font-semibold text-white mt-4 mb-2">Prerequisites</h3>
                <ul className="list-disc list-inside text-slate-300 space-y-1 mb-4">
                    <li>Python 3.10+ (backend)</li>
                    <li>Node.js 20+ (landing page)</li>
                    <li>FFmpeg (audio processing)</li>
                    <li>CUDA GPU recommended (but works on CPU)</li>
                </ul>

                <h3 className="text-lg font-semibold text-white mt-6 mb-2">Quick Start</h3>
                <CodeBlock>{`# Clone the repository
git clone https://github.com/Chandranshukumar01/VoiceForge.git
cd VoiceForge

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # or venv\\Scripts\\activate on Windows
pip install -r requirements.txt
cp .env.example .env

# Generate a secret key
python -c 'import secrets; print(secrets.token_urlsafe(32))'
# Paste the output into VOICEFORGE_SECRET_KEY in your .env

# Start the backend
uvicorn app.main:app --reload

# Landing page (in a new terminal)
cd ../landing
npm install
npm run dev`}</CodeBlock>

                <p className="text-slate-400 mt-4">
                    The backend runs at <code className="text-cyan-400">http://localhost:8000</code> and the landing page at{" "}
                    <code className="text-cyan-400">http://localhost:3000</code>.
                </p>
            </Section>

            <Section id="architecture" title="Architecture" icon={Layers}>
                <p className="text-slate-300 mb-4">VoiceForge uses a 4-tier architecture. Each tier operates independently:</p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                    {[
                        { title: "Local Backend", desc: "FastAPI + PyTorch. Full AI inference on your GPU. 142+ API endpoints.", icon: Server, color: "cyan" },
                        { title: "Hugging Face Space", desc: "Free CPU demo. Gradio UI with TTS + STT for public testing.", icon: Globe, color: "green" },
                        { title: "Vercel Landing", desc: "Next.js 16 + React 19. Browser ML via Transformers.js + WebLLM.", icon: Zap, color: "purple" },
                        { title: "Mobile (Flutter)", desc: "Cross-platform app with ONNX on-device inference.", icon: Cpu, color: "amber" },
                    ].map((tier) => (
                        <div key={tier.title} className="p-4 rounded-xl bg-slate-900/60 border border-slate-800">
                            <div className="flex items-center gap-2 mb-2">
                                <tier.icon className={`w-4 h-4 text-${tier.color}-400`} />
                                <h4 className="font-semibold text-white">{tier.title}</h4>
                            </div>
                            <p className="text-sm text-slate-400">{tier.desc}</p>
                        </div>
                    ))}
                </div>

                <h3 className="text-lg font-semibold text-white mt-6 mb-2">Core Services</h3>
                <div className="overflow-x-auto">
                    <table className="w-full text-sm text-left">
                        <thead className="text-slate-400 border-b border-slate-800">
                            <tr><th className="py-2 pr-4">Service</th><th className="py-2 pr-4">Engine</th><th className="py-2">Purpose</th></tr>
                        </thead>
                        <tbody className="text-slate-300">
                            <tr className="border-b border-slate-800/50"><td className="py-2 pr-4 font-mono text-cyan-400">STT</td><td className="py-2 pr-4">Whisper large-v3-turbo</td><td className="py-2">Speech-to-text transcription</td></tr>
                            <tr className="border-b border-slate-800/50"><td className="py-2 pr-4 font-mono text-cyan-400">TTS</td><td className="py-2 pr-4">Kokoro 82M</td><td className="py-2">Text-to-speech synthesis</td></tr>
                            <tr className="border-b border-slate-800/50"><td className="py-2 pr-4 font-mono text-cyan-400">Clone</td><td className="py-2 pr-4">Fish Speech + XTTS v2</td><td className="py-2">Voice cloning (3-10s reference)</td></tr>
                            <tr className="border-b border-slate-800/50"><td className="py-2 pr-4 font-mono text-cyan-400">Emotion</td><td className="py-2 pr-4">ConvNeXt + DistilBERT</td><td className="py-2">Multimodal emotion detection</td></tr>
                            <tr className="border-b border-slate-800/50"><td className="py-2 pr-4 font-mono text-cyan-400">Translation</td><td className="py-2 pr-4">Argos Translate</td><td className="py-2">Offline translation with QE</td></tr>
                            <tr><td className="py-2 pr-4 font-mono text-cyan-400">NLP</td><td className="py-2 pr-4">RoBERTa + KeyBERT + BART</td><td className="py-2">Sentiment, keywords, summary</td></tr>
                        </tbody>
                    </table>
                </div>
            </Section>

            <Section id="api" title="API Reference" icon={Code}>
                <p className="text-slate-300 mb-4">All endpoints are under <code className="text-cyan-400">/api/v1</code>. The backend serves interactive docs at <code className="text-cyan-400">/docs</code> (Swagger UI).</p>

                <h3 className="text-lg font-semibold text-white mt-6 mb-2">Key Endpoints</h3>
                <div className="space-y-2">
                    {[
                        { method: "POST", path: "/api/v1/stt/transcribe", desc: "Transcribe audio file" },
                        { method: "POST", path: "/api/v1/tts/synthesize", desc: "Generate speech from text" },
                        { method: "POST", path: "/api/v1/cloning/clone", desc: "Clone voice with reference audio" },
                        { method: "POST", path: "/api/v1/analysis/emotion", desc: "Detect emotion from audio" },
                        { method: "POST", path: "/api/v1/translation/translate", desc: "Translate text offline" },
                        { method: "WS", path: "/api/v1/ws/stt", desc: "Real-time streaming STT" },
                        { method: "POST", path: "/api/v1/settings/api-keys", desc: "Add encrypted API key" },
                        { method: "GET", path: "/api/v1/health", desc: "System health + tier info" },
                    ].map((ep) => (
                        <div key={ep.path} className="flex items-center gap-3 p-3 rounded-lg bg-slate-900/40 border border-slate-800/50">
                            <span className={`text-xs font-bold px-2 py-0.5 rounded ${ep.method === "WS" ? "bg-purple-900/50 text-purple-400" : ep.method === "GET" ? "bg-green-900/50 text-green-400" : "bg-blue-900/50 text-blue-400"}`}>
                                {ep.method}
                            </span>
                            <code className="text-sm text-cyan-400 flex-1">{ep.path}</code>
                            <span className="text-xs text-slate-500">{ep.desc}</span>
                        </div>
                    ))}
                </div>
            </Section>

            <Section id="deployment" title="Deployment" icon={Globe}>
                <h3 className="text-lg font-semibold text-white mt-4 mb-2">Hugging Face Spaces</h3>
                <p className="text-slate-300 mb-2">The HF Space auto-deploys via GitHub Actions when you push to <code className="text-cyan-400">hf_space/</code>.</p>
                <CodeBlock>{`# Manual deploy (if needed)
git subtree push --prefix hf_space origin hf-deploy`}</CodeBlock>

                <h3 className="text-lg font-semibold text-white mt-6 mb-2">Vercel Landing</h3>
                <p className="text-slate-300 mb-2">Connected to GitHub. Pushes to <code className="text-cyan-400">landing/</code> auto-deploy.</p>

                <h3 className="text-lg font-semibold text-white mt-6 mb-2">Docker (Local)</h3>
                <CodeBlock>{`cd backend
docker build -t voiceforge .
docker run -p 8000:8000 --gpus all voiceforge`}</CodeBlock>
            </Section>

            <Section id="browser-ml" title="Browser ML" icon={Cpu}>
                <p className="text-slate-300 mb-4">VoiceForge can run several AI models directly in the browser for privacy and offline support:</p>
                <div className="space-y-3">
                    {[
                        { name: "WebLLM", desc: "Llama 3.2 1B/3B chat in-browser via WebGPU", file: "browser-llm.ts" },
                        { name: "Browser STT", desc: "Whisper Tiny/Base via Transformers.js WASM", file: "browser-stt.ts" },
                        { name: "Browser Emotion", desc: "ViT face emotion detection via ONNX Runtime Web", file: "browser-emotion.ts" },
                        { name: "IntelligentLLM Router", desc: "Auto-routes: Browser → API → Ollama with privacy awareness", file: "intelligent-llm.ts" },
                    ].map((m) => (
                        <div key={m.name} className="p-3 rounded-lg bg-slate-900/40 border border-slate-800/50">
                            <div className="font-medium text-white">{m.name}</div>
                            <div className="text-sm text-slate-400">{m.desc}</div>
                            <div className="text-xs text-slate-600 mt-1 font-mono">src/lib/{m.file}</div>
                        </div>
                    ))}
                </div>
            </Section>

            <Section id="privacy" title="Privacy & Security" icon={Shield}>
                <ul className="list-disc list-inside text-slate-300 space-y-2">
                    <li><strong>Local-first:</strong> All core AI runs on your machine. No data leaves your device by default.</li>
                    <li><strong>Encrypted keys:</strong> API keys stored with AES-256 Fernet encryption locally.</li>
                    <li><strong>GDPR compliance:</strong> Right to erasure, data export, consent management, auto-purge.</li>
                    <li><strong>Rate limiting:</strong> Per-minute (60), per-hour (500), per-day (2000) to prevent abuse.</li>
                    <li><strong>Sensitive routing:</strong> IntelligentLLM router never sends sensitive data to cloud APIs.</li>
                </ul>
            </Section>
        </div>
    );
}
