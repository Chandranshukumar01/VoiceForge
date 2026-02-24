"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import { Download, Pause, Play, X, HardDrive, Cpu, Zap, AlertTriangle, CheckCircle, Loader2 } from "lucide-react";

interface DownloadProgress {
    model_id: string;
    status: string;
    percentage: number;
    downloaded_mb: number;
    total_mb: number;
    speed_mbps: number;
    error: string | null;
}

interface ModelOption {
    id: string;
    name: string;
    description: string;
    size_mb: number;
    min_ram_gb: number;
    recommended_tier: string;
    url: string;
}

const AVAILABLE_MODELS: ModelOption[] = [
    {
        id: "whisper-tiny",
        name: "Whisper Tiny",
        description: "Fastest STT, lowest accuracy. Works on any device.",
        size_mb: 75,
        min_ram_gb: 2,
        recommended_tier: "lite",
        url: "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin"
    },
    {
        id: "whisper-base",
        name: "Whisper Base",
        description: "Balanced STT quality. Good for most devices.",
        size_mb: 142,
        min_ram_gb: 4,
        recommended_tier: "small",
        url: "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin"
    },
    {
        id: "whisper-large-v3-turbo",
        name: "Whisper Large v3 Turbo",
        description: "Best quality STT. Requires GPU for real-time.",
        size_mb: 1550,
        min_ram_gb: 10,
        recommended_tier: "large",
        url: "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin"
    },
    {
        id: "kokoro-82m",
        name: "Kokoro TTS 82M",
        description: "High-quality neural TTS with multiple voices.",
        size_mb: 330,
        min_ram_gb: 4,
        recommended_tier: "small",
        url: "https://huggingface.co/hexgrad/Kokoro-82M/resolve/main/kokoro-v0_19.pth"
    },
];

function formatSize(mb: number): string {
    if (mb >= 1024) return `${(mb / 1024).toFixed(1)} GB`;
    return `${Math.round(mb)} MB`;
}

function getTierBadge(tier: string) {
    const colors: Record<string, string> = {
        lite: "bg-emerald-900/50 text-emerald-400 border-emerald-500/30",
        small: "bg-blue-900/50 text-blue-400 border-blue-500/30",
        large: "bg-purple-900/50 text-purple-400 border-purple-500/30",
    };
    return colors[tier] || colors.small;
}

export function ModelDownloadDialog() {
    const [downloads, setDownloads] = useState<Record<string, DownloadProgress>>({});
    const wsRefs = useRef<Record<string, WebSocket>>({});

    const connectWs = useCallback((modelId: string) => {
        if (wsRefs.current[modelId]) return;

        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const ws = new WebSocket(`${protocol}//${window.location.host}/api/v1/downloads/ws/${modelId}`);

        ws.onmessage = (event) => {
            const data: DownloadProgress = JSON.parse(event.data);
            setDownloads(prev => ({ ...prev, [modelId]: data }));
            if (data.status === "completed" || data.status === "error") {
                ws.close();
                delete wsRefs.current[modelId];
            }
        };

        ws.onclose = () => { delete wsRefs.current[modelId]; };
        wsRefs.current[modelId] = ws;
    }, []);

    const startDownload = async (model: ModelOption) => {
        try {
            await fetch("/api/v1/downloads/start", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ model_id: model.id, url: model.url })
            });
            setDownloads(prev => ({
                ...prev,
                [model.id]: {
                    model_id: model.id, status: "downloading", percentage: 0,
                    downloaded_mb: 0, total_mb: model.size_mb, speed_mbps: 0, error: null
                }
            }));
            connectWs(model.id);
        } catch (err) {
            console.error("Failed to start download:", err);
        }
    };

    const controlDownload = async (modelId: string, action: "pause" | "resume" | "stop") => {
        await fetch(`/api/v1/downloads/${modelId}/${action}`, { method: "POST" });
    };

    useEffect(() => {
        return () => {
            Object.values(wsRefs.current).forEach(ws => ws.close());
        };
    }, []);

    return (
        <div className="w-full max-w-4xl mx-auto p-6 rounded-2xl bg-[#0f172a]/80 backdrop-blur-xl border border-cyan-500/20 shadow-2xl shadow-cyan-900/20 text-slate-200">
            <div className="flex items-center gap-3 mb-6 pb-6 border-b border-slate-700/50">
                <div className="p-3 rounded-xl bg-cyan-950/50 text-cyan-400">
                    <HardDrive className="w-6 h-6" />
                </div>
                <div>
                    <h2 className="text-2xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
                        Model Downloads
                    </h2>
                    <p className="text-sm text-slate-400 mt-1">
                        Download AI models for local, private inference. Choose models based on your hardware.
                    </p>
                </div>
            </div>

            <div className="space-y-4">
                {AVAILABLE_MODELS.map((model) => {
                    const dl = downloads[model.id];
                    const isActive = dl && !["completed", "error", "stopped"].includes(dl.status);

                    return (
                        <div
                            key={model.id}
                            className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 hover:border-cyan-500/30 transition-all"
                        >
                            <div className="flex items-start justify-between gap-4">
                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center gap-2 mb-1">
                                        <h3 className="font-semibold text-slate-100">{model.name}</h3>
                                        <span className={`text-xs px-2 py-0.5 rounded-md border ${getTierBadge(model.recommended_tier)}`}>
                                            {model.recommended_tier}
                                        </span>
                                        <span className="text-xs text-slate-500">{formatSize(model.size_mb)}</span>
                                    </div>
                                    <p className="text-sm text-slate-400">{model.description}</p>
                                    <p className="text-xs text-slate-500 mt-1 flex items-center gap-1">
                                        <Cpu className="w-3 h-3" /> Min {model.min_ram_gb} GB RAM
                                    </p>
                                </div>

                                <div className="flex items-center gap-2 shrink-0">
                                    {dl?.status === "completed" ? (
                                        <span className="flex items-center gap-1 text-emerald-400 text-sm font-medium">
                                            <CheckCircle className="w-4 h-4" /> Ready
                                        </span>
                                    ) : isActive ? (
                                        <>
                                            {dl.status === "paused" ? (
                                                <button onClick={() => controlDownload(model.id, "resume")} className="p-2 rounded-lg bg-cyan-950/50 text-cyan-400 hover:bg-cyan-900/50 transition-colors" title="Resume">
                                                    <Play className="w-4 h-4" />
                                                </button>
                                            ) : (
                                                <button onClick={() => controlDownload(model.id, "pause")} className="p-2 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700 transition-colors" title="Pause">
                                                    <Pause className="w-4 h-4" />
                                                </button>
                                            )}
                                            <button onClick={() => controlDownload(model.id, "stop")} className="p-2 rounded-lg bg-red-950/50 text-red-400 hover:bg-red-900/50 transition-colors" title="Cancel">
                                                <X className="w-4 h-4" />
                                            </button>
                                        </>
                                    ) : (
                                        <button
                                            onClick={() => startDownload(model)}
                                            className="px-4 py-2 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-sm font-medium shadow-lg shadow-cyan-900/30 transition-all flex items-center gap-2"
                                        >
                                            <Download className="w-4 h-4" /> Download
                                        </button>
                                    )}
                                </div>
                            </div>

                            {/* Progress bar */}
                            {isActive && (
                                <div className="mt-3">
                                    <div className="flex justify-between text-xs text-slate-400 mb-1">
                                        <span>{dl.status === "paused" ? "Paused" : `${dl.speed_mbps.toFixed(1)} MB/s`}</span>
                                        <span>{dl.percentage.toFixed(1)}% — {dl.downloaded_mb.toFixed(1)} / {dl.total_mb.toFixed(1)} MB</span>
                                    </div>
                                    <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                                        <div
                                            className={`h-full rounded-full transition-all duration-300 ${dl.status === "paused"
                                                    ? "bg-amber-500"
                                                    : "bg-gradient-to-r from-cyan-500 to-blue-500"
                                                }`}
                                            style={{ width: `${dl.percentage}%` }}
                                        />
                                    </div>
                                </div>
                            )}

                            {dl?.status === "error" && (
                                <div className="mt-3 p-2 rounded-lg bg-red-950/30 border border-red-500/20 flex items-center gap-2 text-red-400 text-xs">
                                    <AlertTriangle className="w-4 h-4 shrink-0" />
                                    {dl.error || "Download failed"}
                                </div>
                            )}
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
