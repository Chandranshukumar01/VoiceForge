'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Cloud, Cpu, Monitor, Zap, AlertTriangle, ArrowRight, X } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useTransparency, TransparentAlerts } from './TransparencyNotifications';

interface RouteChooserProps {
    isOpen: boolean;
    onClose: () => void;
}

export function RouteChooserDialog({ isOpen, onClose }: RouteChooserProps) {
    const router = useRouter();
    const { notify } = useTransparency();
    const [ramInfo, setRamInfo] = useState<number | null>(null);

    useEffect(() => {
        // Basic heuristics for hardware detection (navigator.deviceMemory is only in Chrome)
        if (typeof navigator !== 'undefined' && 'deviceMemory' in navigator) {
            setRamInfo((navigator as any).deviceMemory);
        }
    }, []);

    const getRecommendation = () => {
        if (ramInfo !== null) {
            if (ramInfo <= 4) return 'cloud';
            if (ramInfo > 4 && ramInfo < 16) return 'hybrid';
            return 'local';
        }
        return 'cloud'; // Default safe
    };

    const recommendedRoute = getRecommendation();

    const handleSelectRoute = (route: 'cloud' | 'hybrid' | 'local') => {
        // If user with low RAM chooses heavy local, warn them using the Transparency framework
        if (route === 'local' && ramInfo && ramInfo <= 4) {
            notify({
                type: 'hardware',
                title: '⚠️ Heavy Model Warning',
                message: 'You selected Local GPU mode, but we detected 4GB or less of RAM. Loading this will be extremely slow. Proceeding anyway based on your choice.',
                duration: 8000,
                icon: <AlertTriangle className="w-5 h-5 text-orange-400" />
            });
        } else if (route === 'cloud') {
            notify({
                type: 'info',
                title: '☁️ Cloud Architecture Selected',
                message: 'You are bound by Cloud limits. Extremely heavy models (like Fish Speech) are disabled to prevent timeouts.',
                duration: 5000,
                icon: <Cloud className="w-5 h-5 text-blue-400" />
            });
        }

        // Set preference in session/local storage for the demo page
        if (typeof window !== 'undefined') {
            localStorage.setItem('vf_architecture_preference', route);
        }

        onClose();
        router.push('/demo');
    };

    if (!isOpen) return null;

    return (
        <AnimatePresence>
            <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="absolute inset-0 bg-slate-950/80 backdrop-blur-sm"
                    onClick={onClose}
                />

                <motion.div
                    initial={{ opacity: 0, scale: 0.95, y: 20 }}
                    animate={{ opacity: 1, scale: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.95, y: 20 }}
                    className="relative w-full max-w-4xl bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl overflow-hidden"
                >
                    <div className="p-6 border-b border-slate-800 flex justify-between items-center">
                        <div>
                            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                                <Zap className="w-6 h-6 text-blue-500" />
                                Select Hardware Architecture
                            </h2>
                            <p className="text-slate-400 text-sm mt-1">
                                {ramInfo
                                    ? `We detected ~${ramInfo}GB RAM. We recommend the ${recommendedRoute === 'cloud' ? 'Cloud' : recommendedRoute === 'hybrid' ? 'Hybrid' : 'Local'} architecture.`
                                    : 'Choose the backend pipeline that fits your current device.'}
                            </p>
                        </div>
                        <button onClick={onClose} className="text-slate-400 hover:text-white transition-colors bg-slate-800 hover:bg-slate-700 p-2 rounded-full">
                            <X className="w-5 h-5" />
                        </button>
                    </div>

                    <div className="p-6 grid md:grid-cols-3 gap-6">

                        {/* Path A: Cloud */}
                        <div
                            className={`relative group bg-slate-950/50 border rounded-xl p-5 hover:bg-slate-800/80 transition-all cursor-pointer ${recommendedRoute === 'cloud' ? 'border-blue-500/50 shadow-[0_0_15px_rgba(59,130,246,0.1)]' : 'border-slate-800'}`}
                            onClick={() => handleSelectRoute('cloud')}
                        >
                            {recommendedRoute === 'cloud' && <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-blue-600 text-white text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">Recommended</div>}
                            <Cloud className="w-8 h-8 text-blue-400 mb-4" />
                            <h3 className="text-lg font-bold text-white mb-2">Path A: Cloud APIs</h3>
                            <p className="text-xs text-slate-400 mb-4">Mobile & legacy devices. No local processing required. Heavily restricted by free-tier limits.</p>

                            <div className="space-y-2 mb-6">
                                <div className="flex items-center gap-2 text-xs text-green-400"><Monitor className="w-3 h-3" /> &lt;4GB RAM</div>
                                <div className="flex items-center gap-2 text-xs text-slate-300"><span className="text-green-500">✓</span> Whisper Base</div>
                                <div className="flex items-center gap-2 text-xs text-slate-300"><span className="text-green-500">✓</span> Kokoro TTS</div>
                                <div className="flex items-center gap-2 text-xs text-red-400 opacity-60"><span className="text-red-500">✗</span> Hand Signs / Lip Read</div>
                            </div>

                            <button className="w-full py-2 bg-blue-600/20 text-blue-400 border border-blue-500/30 group-hover:bg-blue-600 group-hover:text-white rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2">
                                Launch Cloud <ArrowRight className="w-4 h-4" />
                            </button>
                        </div>

                        {/* Path B: Hybrid */}
                        <div
                            className={`relative group bg-slate-950/50 border rounded-xl p-5 hover:bg-slate-800/80 transition-all cursor-pointer ${recommendedRoute === 'hybrid' ? 'border-purple-500/50 shadow-[0_0_15px_rgba(168,85,247,0.1)]' : 'border-slate-800'}`}
                            onClick={() => handleSelectRoute('hybrid')}
                        >
                            {recommendedRoute === 'hybrid' && <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-purple-600 text-white text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">Recommended</div>}
                            <Monitor className="w-8 h-8 text-purple-400 mb-4" />
                            <h3 className="text-lg font-bold text-white mb-2">Path B: Browser ML</h3>
                            <p className="text-xs text-slate-400 mb-4">Modern PCs. Executes lightweight AI models directly inside your browser via WebGPU.</p>

                            <div className="space-y-2 mb-6">
                                <div className="flex items-center gap-2 text-xs text-green-400"><Monitor className="w-3 h-3" /> 4GB-8GB RAM</div>
                                <div className="flex items-center gap-2 text-xs text-slate-300"><span className="text-green-500">✓</span> Offline Web Whisper</div>
                                <div className="flex items-center gap-2 text-xs text-slate-300"><span className="text-green-500">✓</span> WebLLM (Llama 3 3B)</div>
                                <div className="flex items-center gap-2 text-xs text-red-400 opacity-60"><span className="text-red-500">✗</span> Heavy Voice Cloning</div>
                            </div>

                            <button className="w-full py-2 bg-purple-600/20 text-purple-400 border border-purple-500/30 group-hover:bg-purple-600 group-hover:text-white rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2">
                                Launch Hybrid <ArrowRight className="w-4 h-4" />
                            </button>
                        </div>

                        {/* Path C: Local */}
                        <div
                            className={`relative group bg-slate-950/50 border rounded-xl p-5 hover:bg-slate-800/80 transition-all cursor-pointer ${recommendedRoute === 'local' ? 'border-emerald-500/50 shadow-[0_0_15px_rgba(16,185,129,0.1)]' : 'border-slate-800'}`}
                            onClick={() => handleSelectRoute('local')}
                        >
                            {recommendedRoute === 'local' && <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-emerald-600 text-white text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wider">Recommended</div>}
                            <Cpu className="w-8 h-8 text-emerald-400 mb-4" />
                            <h3 className="text-lg font-bold text-white mb-2">Path C: Local GPU</h3>
                            <p className="text-xs text-slate-400 mb-4">Enthusiast rigs. Unlocks the entire roadmap. Connects to the local FastAPI Python server.</p>

                            <div className="space-y-2 mb-6">
                                <div className="flex items-center gap-2 text-xs text-green-400"><Monitor className="w-3 h-3" /> 8GB+ System & VRAM</div>
                                <div className="flex items-center gap-2 text-xs text-slate-300"><span className="text-green-500">✓</span> VALLR Lip Reading</div>
                                <div className="flex items-center gap-2 text-xs text-slate-300"><span className="text-green-500">✓</span> Fish Speech (&lt;3s Gen)</div>
                                <div className="flex items-center gap-2 text-xs text-slate-300"><span className="text-green-500">✓</span> YOLOv11 Sign Parser</div>
                            </div>

                            <button className="w-full py-2 bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 group-hover:bg-emerald-600 group-hover:text-white rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2">
                                Launch Local <ArrowRight className="w-4 h-4" />
                            </button>
                        </div>

                    </div>
                </motion.div>
            </div>
        </AnimatePresence>
    );
}
