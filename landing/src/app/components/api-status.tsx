'use client';

import { useHFSpace } from '../hooks/use-hf-space';
import { Activity, Loader2, Wifi, ServerOff } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export function ApiStatus() {
    const { status } = useHFSpace();

    return (
        <div className="flex justify-center mb-8">
            <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="flex items-center gap-3 px-4 py-2 bg-slate-900/60 backdrop-blur-md rounded-full border border-slate-800"
            >
                <div className="relative flex items-center justify-center w-5 h-5">
                    {status.online ? (
                        <>
                            <span className="absolute inline-flex h-full w-full rounded-full bg-emerald-500 opacity-20 animate-ping"></span>
                            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                        </>
                    ) : (
                        <>
                            <span className="absolute inline-flex h-full w-full rounded-full bg-amber-500 opacity-20 animate-pulse"></span>
                            <span className="relative inline-flex rounded-full h-2 w-2 bg-amber-500"></span>
                        </>
                    )}
                </div>

                <div className="flex flex-col items-start pr-2 border-r border-slate-700/50 mr-2">
                    <span className="text-xs uppercase tracking-wide font-semibold text-slate-400">
                        Hugging Face Inference
                    </span>
                    <span className={`text-sm font-medium ${status.online ? 'text-emerald-400' : 'text-amber-400'}`}>
                        {status.online ? 'Online - Ready' : 'Waking Up (Cold Start)'}
                    </span>
                </div>

                {status.online && (
                    <div className="flex items-center gap-1 text-slate-400 text-sm">
                        <Activity className="w-3.5 h-3.5" />
                        <span>{status.latency}ms</span>
                    </div>
                )}
            </motion.div>
        </div>
    );
}
