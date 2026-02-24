"use client";

import { useState } from "react";
import { Volume2, Play, Loader2, ArrowLeft, AlertCircle } from "lucide-react";
import Link from "next/link";

const VOICES = [
    { id: "af_bella", name: "Bella", desc: "Warm, natural female voice" },
    { id: "af_sarah", name: "Sarah", desc: "Clear, professional female voice" },
    { id: "am_adam", name: "Adam", desc: "Deep, confident male voice" },
    { id: "am_michael", name: "Michael", desc: "Friendly, conversational male voice" },
];

const SAMPLE_TEXTS = [
    "Welcome to VoiceForge. Your voice, your rules, zero API costs.",
    "The quick brown fox jumps over the lazy dog near the riverbank.",
    "In the year 2026, AI voice agents run entirely on your local GPU.",
];

export default function TTSDemoPage() {
    const [text, setText] = useState(SAMPLE_TEXTS[0]);
    const [voice, setVoice] = useState("af_bella");
    const [generating, setGenerating] = useState(false);
    const [audioUrl, setAudioUrl] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);

    const generateSpeech = async () => {
        if (!text.trim()) return;
        setGenerating(true);
        setError(null);
        setAudioUrl(null);

        try {
            const res = await fetch("/api/proxy/tts", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text, voice }),
            });

            if (!res.ok) throw new Error("TTS generation failed");
            const blob = await res.blob();
            const url = URL.createObjectURL(blob);
            setAudioUrl(url);
        } catch (err) {
            setError("Speech generation failed. The backend may be offline.");
        } finally {
            setGenerating(false);
        }
    };

    return (
        <div className="min-h-screen bg-slate-950 text-white flex flex-col items-center justify-center px-4 py-12">
            <div className="w-full max-w-2xl">
                <Link href="/demo" className="inline-flex items-center gap-2 text-slate-400 hover:text-cyan-400 transition-colors mb-8 text-sm">
                    <ArrowLeft className="w-4 h-4" /> Back to Demo
                </Link>

                <h1 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent mb-2">
                    Text-to-Speech
                </h1>
                <p className="text-slate-400 mb-8">Type text and hear it spoken aloud with Kokoro TTS. Choose from multiple voices.</p>

                <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-xl space-y-6">
                    {/* Text input */}
                    <div>
                        <label className="block text-sm font-medium text-slate-400 mb-2">Text to speak</label>
                        <textarea
                            value={text}
                            onChange={(e) => setText(e.target.value)}
                            rows={3}
                            maxLength={500}
                            className="w-full bg-slate-800/50 border border-slate-700 rounded-xl px-4 py-3 text-sm focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 outline-none transition-all resize-none"
                            placeholder="Type something to speak..."
                        />
                        <div className="flex justify-between mt-1">
                            <div className="flex gap-1">
                                {SAMPLE_TEXTS.map((s, i) => (
                                    <button
                                        key={i}
                                        onClick={() => setText(s)}
                                        className="text-xs text-slate-500 hover:text-cyan-400 transition-colors px-2 py-0.5 rounded bg-slate-800/50"
                                    >
                                        Sample {i + 1}
                                    </button>
                                ))}
                            </div>
                            <span className="text-xs text-slate-600">{text.length}/500</span>
                        </div>
                    </div>

                    {/* Voice selector */}
                    <div>
                        <label className="block text-sm font-medium text-slate-400 mb-2">Voice</label>
                        <div className="grid grid-cols-2 gap-2">
                            {VOICES.map((v) => (
                                <button
                                    key={v.id}
                                    onClick={() => setVoice(v.id)}
                                    className={`p-3 rounded-xl text-left transition-all border ${voice === v.id
                                            ? "border-cyan-500 bg-cyan-950/30 text-white"
                                            : "border-slate-700 bg-slate-800/30 text-slate-400 hover:border-slate-600"
                                        }`}
                                >
                                    <div className="font-medium text-sm">{v.name}</div>
                                    <div className="text-xs text-slate-500">{v.desc}</div>
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Generate button */}
                    <button
                        onClick={generateSpeech}
                        disabled={generating || !text.trim()}
                        className="w-full py-3 px-4 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium rounded-xl shadow-lg shadow-cyan-900/30 transition-all flex items-center justify-center gap-2"
                    >
                        {generating ? <Loader2 className="w-5 h-5 animate-spin" /> : <Volume2 className="w-5 h-5" />}
                        {generating ? "Generating..." : "Generate Speech"}
                    </button>

                    {/* Audio player */}
                    {audioUrl && (
                        <div className="p-4 rounded-xl bg-slate-800/50 border border-slate-700">
                            <p className="text-xs text-slate-500 mb-2">Generated audio:</p>
                            <audio controls src={audioUrl} className="w-full" autoPlay />
                        </div>
                    )}

                    {error && (
                        <div className="flex items-center gap-2 p-3 rounded-lg bg-red-950/30 border border-red-500/20 text-red-400 text-sm">
                            <AlertCircle className="w-4 h-4 shrink-0" /> {error}
                        </div>
                    )}
                </div>

                <p className="text-xs text-slate-600 text-center mt-4">
                    Powered by Kokoro 82M TTS via Hugging Face Spaces.
                </p>
            </div>
        </div>
    );
}
