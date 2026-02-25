'use client';

import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Download, Pause, Play, X, Headphones, CheckCircle2, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react';

export interface ModelOption {
    id: string;
    name: string;
    description: string;
    size: string;
    vram: string;
    accuracy: string;
    defaultEta: string;
    isRecommended: boolean;
    warning?: string;
}

const defaultModels: ModelOption[] = [
    {
        id: "xtts_v2",
        name: "XTTS v2",
        description: "Excellent multi-lingual cloning. Best balance of speed and quality.",
        size: "1.8 GB",
        vram: "8GB+ VRAM",
        accuracy: "High (Clean Audio)",
        defaultEta: "2m 30s",
        isRecommended: true
    },
    {
        id: "fish_speech",
        name: "Fish Speech",
        description: "State-of-the-art fast cloning with zero-shot capability.",
        size: "2.4 GB",
        vram: "24GB+ VRAM",
        accuracy: "SOTA (Noisy Audio)",
        defaultEta: "3m 45s",
        isRecommended: false,
        warning: "May be slow or crash on systems with less than 16GB VRAM."
    }
];

export function ModelDownloadManager({
    models = defaultModels,
    onComplete
}: {
    models?: ModelOption[],
    onComplete?: (modelId: string) => void
}) {
    const [selectedModel, setSelectedModel] = useState<ModelOption | null>(null);
    const [isDownloading, setIsDownloading] = useState(false);
    const [isPaused, setIsPaused] = useState(false);
    const [progress, setProgress] = useState(0);
    const [speed, setSpeed] = useState('0 MB/s');
    const [eta, setEta] = useState('');
    const [isMinimized, setIsMinimized] = useState(false);
    const [previewing, setPreviewing] = useState<string | null>(null);

    const autoHideTimeout = useRef<NodeJS.Timeout | null>(null);

    // Auto-hide logic when downloading
    useEffect(() => {
        if (isDownloading && !isPaused && !isMinimized) {
            if (autoHideTimeout.current) clearTimeout(autoHideTimeout.current);
            autoHideTimeout.current = setTimeout(() => {
                setIsMinimized(true);
            }, 5000);
        }
        return () => {
            if (autoHideTimeout.current) clearTimeout(autoHideTimeout.current);
        };
    }, [isDownloading, isPaused, isMinimized]);

    // Mock download progress
    useEffect(() => {
        if (isDownloading && !isPaused && progress < 100) {
            const interval = setInterval(() => {
                setProgress(prev => {
                    const next = prev + Math.random() * 2;
                    if (next >= 100) {
                        clearInterval(interval);
                        setTimeout(() => {
                            if (onComplete && selectedModel) onComplete(selectedModel.id);
                        }, 1000);
                        return 100;
                    }
                    return next;
                });

                setSpeed(`${(Math.random() * 15 + 5).toFixed(1)} MB/s`);

                if (selectedModel) {
                    const remainingPercent = 100 - progress;
                    const estimatedSeconds = Math.floor(remainingPercent * 1.5);
                    const mins = Math.floor(estimatedSeconds / 60);
                    const secs = estimatedSeconds % 60;
                    setEta(`${mins}m ${secs}s`);
                }
            }, 500);
            return () => clearInterval(interval);
        }
    }, [isDownloading, isPaused, progress, selectedModel, onComplete]);

    const handleStartDownload = (model: ModelOption) => {
        setSelectedModel(model);
        setIsDownloading(true);
        setProgress(0);
        setIsPaused(false);
        setIsMinimized(false);
    };

    const handlePauseResume = (e: React.MouseEvent) => {
        e.stopPropagation();
        setIsPaused(!isPaused);
        if (isPaused && autoHideTimeout.current) {
            clearTimeout(autoHideTimeout.current);
            autoHideTimeout.current = setTimeout(() => setIsMinimized(true), 5000);
        }
    };

    const handleCancel = (e: React.MouseEvent) => {
        e.stopPropagation();
        setIsDownloading(false);
        setProgress(0);
        setSelectedModel(null);
    };

    const handlePreview = (e: React.MouseEvent, modelId: string) => {
        e.stopPropagation();
        if (previewing === modelId) setPreviewing(null);
        else {
            setPreviewing(modelId);
            setTimeout(() => setPreviewing(null), 3000);
        }
    };

    if (!isDownloading && !selectedModel) {
        return (
            <div className="bg-slate-900 border border-slate-700/50 backdrop-blur-xl rounded-xl p-6 text-white w-full max-w-2xl shadow-xl">
                <h3 className="text-xl font-bold mb-2 flex items-center gap-2">
                    <Download className="w-5 h-5 text-blue-400" />
                    Choose Local Model
                </h3>
                <p className="text-sm text-slate-400 mb-6 border-b border-slate-800 pb-4">
                    VoiceForge requires a local model to execute tasks on your GPU. Please select one based on your VRAM limits.
                </p>

                <div className="space-y-4">
                    {models.map(model => (
                        <div key={model.id} className={`p-4 rounded-lg border transition-colors ${model.isRecommended ? 'bg-blue-900/10 border-blue-500/50 hover:bg-blue-900/20' : 'bg-slate-800/40 border-slate-700 hover:bg-slate-800/60'}`}>
                            <div className="flex justify-between items-start mb-2">
                                <div>
                                    <div className="flex items-center gap-2">
                                        <h4 className="font-semibold text-lg">{model.name}</h4>
                                        {model.isRecommended && <span className="bg-blue-500/20 text-blue-300 text-xs px-2 py-0.5 rounded-full flex items-center gap-1"><CheckCircle2 className="w-3 h-3" /> Recommended</span>}
                                    </div>
                                    <p className="text-xs text-slate-400 mt-1">{model.description}</p>
                                </div>
                                <button
                                    onClick={(e) => handlePreview(e, model.id)}
                                    className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-2 transition-colors ${previewing === model.id ? 'bg-purple-500/20 text-purple-300' : 'bg-slate-700 hover:bg-slate-600 text-slate-200'}`}
                                >
                                    <Headphones className="w-3 h-3" />
                                    {previewing === model.id ? 'Playing Sample...' : 'Preview Audio'}
                                </button>
                            </div>

                            <div className="grid grid-cols-2 lg:grid-cols-4 gap-2 text-xs text-slate-300 mb-4 mt-4">
                                <div className="bg-slate-950/50 p-2 rounded border border-slate-800">
                                    <div className="text-slate-500 mb-1">Download Size</div>
                                    <div className="font-mono text-slate-200">{model.size}</div>
                                </div>
                                <div className="bg-slate-950/50 p-2 rounded border border-slate-800">
                                    <div className="text-slate-500 mb-1">Required VRAM</div>
                                    <div className={`font-mono ${model.vram.includes('24GB') ? 'text-orange-400' : 'text-green-400'}`}>{model.vram}</div>
                                </div>
                                <div className="bg-slate-950/50 p-2 rounded border border-slate-800">
                                    <div className="text-slate-500 mb-1">Accuracy Meta</div>
                                    <div className="font-mono text-slate-200">{model.accuracy}</div>
                                </div>
                                <div className="bg-slate-950/50 p-2 rounded border border-slate-800">
                                    <div className="text-slate-500 mb-1">Est. Time</div>
                                    <div className="font-mono text-slate-200">{model.defaultEta}</div>
                                </div>
                            </div>

                            {model.warning && (
                                <div className="flex items-start gap-2 text-xs text-orange-400 bg-orange-950/50 border border-orange-900/50 p-2.5 rounded mb-4">
                                    <AlertTriangle className="w-4 h-4 shrink-0" />
                                    <p>{model.warning}</p>
                                </div>
                            )}

                            <button
                                onClick={() => handleStartDownload(model)}
                                className="w-full py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-md font-medium text-sm transition-colors flex items-center justify-center gap-2"
                            >
                                <Download className="w-4 h-4" />
                                Initialize Download ({model.size})
                            </button>
                        </div>
                    ))}
                </div>
            </div>
        );
    }

    // Active Download View
    return (
        <AnimatePresence>
            <motion.div
                layout
                initial={{ opacity: 0, y: 50 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.9 }}
                className={`fixed z-50 right-6 bottom-6 bg-slate-900 border border-slate-700 shadow-2xl rounded-xl text-white overflow-hidden backdrop-blur-xl ${isMinimized ? 'w-80 cursor-pointer hover:border-slate-600 transition-colors' : 'w-[400px]'}`}
                onClick={() => isMinimized && setIsMinimized(false)}
            >
                <div className="p-4">
                    <div className="flex justify-between items-center mb-3">
                        <h3 className="font-bold text-sm flex items-center gap-2">
                            <Download className={`w-4 h-4 ${isPaused ? 'text-slate-400' : 'text-blue-400 animate-pulse'}`} />
                            {progress >= 100 ? 'Download Complete' : `Fetching ${selectedModel?.name}`}
                        </h3>
                        <button
                            onClick={(e) => { e.stopPropagation(); setIsMinimized(!isMinimized); }}
                            className="p-1.5 hover:bg-slate-800 rounded-md text-slate-400 hover:text-white transition-colors"
                            title={isMinimized ? "Expand Details" : "Hide Details"}
                        >
                            {isMinimized ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                        </button>
                    </div>

                    <div className="relative h-2.5 bg-slate-800 rounded-full overflow-hidden mb-2">
                        <motion.div
                            className={`absolute top-0 left-0 h-full ${progress >= 100 ? 'bg-emerald-500' : isPaused ? 'bg-amber-500' : 'bg-blue-500'}`}
                            initial={{ width: 0 }}
                            animate={{ width: `${progress}%` }}
                            transition={{ ease: "linear" }}
                        />
                    </div>

                    <div className="flex justify-between items-center text-xs text-slate-400 font-mono">
                        <span className={progress >= 100 ? "text-emerald-400" : "text-slate-300"}>{progress.toFixed(1)}%</span>
                        {!isMinimized && progress < 100 && (
                            <span>{isPaused ? 'Paused' : `${speed} • ETA: ${eta}`}</span>
                        )}
                    </div>

                    <AnimatePresence>
                        {!isMinimized && (
                            <motion.div
                                initial={{ height: 0, opacity: 0 }}
                                animate={{ height: 'auto', opacity: 1 }}
                                exit={{ height: 0, opacity: 0 }}
                                className="overflow-hidden"
                            >
                                <div className="mt-4 pt-4 border-t border-slate-800 flex justify-between items-center">
                                    <div className="text-xs text-slate-500">
                                        <span className="font-semibold text-slate-300">{(parseFloat(selectedModel?.size || '0') * (progress / 100)).toFixed(1)} GB</span> of {selectedModel?.size}
                                    </div>

                                    {progress < 100 ? (
                                        <div className="flex gap-2">
                                            <button
                                                onClick={handlePauseResume}
                                                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded text-xs font-medium flex items-center gap-1.5 transition-colors"
                                            >
                                                {isPaused ? <Play className="w-3 h-3" /> : <Pause className="w-3 h-3" />}
                                                {isPaused ? 'Resume' : 'Pause'}
                                            </button>
                                            <button
                                                onClick={handleCancel}
                                                className="p-1.5 bg-slate-800 hover:bg-red-900/50 hover:text-red-400 text-slate-400 rounded transition-colors"
                                                title="Cancel Download"
                                            >
                                                <X className="w-4 h-4" />
                                            </button>
                                        </div>
                                    ) : (
                                        <button
                                            onClick={() => {
                                                setSelectedModel(null);
                                                setIsDownloading(false);
                                            }}
                                            className="px-4 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold transition-colors flex items-center gap-2"
                                        >
                                            <CheckCircle2 className="w-4 h-4" />
                                            Ready to Use
                                        </button>
                                    )}
                                </div>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </motion.div>
        </AnimatePresence>
    );
}
