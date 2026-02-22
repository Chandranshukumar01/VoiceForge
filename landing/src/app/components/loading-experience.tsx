'use client';

import { motion, AnimatePresence } from 'framer-motion';
import { useState, useEffect } from 'react';

export function LoadingExperience({ children }: { children: React.ReactNode }) {
  const [loading, setLoading] = useState(true);
  const [progress, setProgress] = useState(0);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    const stages = [
      { progress: 10, delay: 100, text: 'Initializing WebGPU...' },
      { progress: 35, delay: 300, text: 'Compiling TSL shaders...' },
      { progress: 60, delay: 500, text: 'Loading neural networks...' },
      { progress: 85, delay: 700, text: 'Synchronizing audio engine...' },
      { progress: 100, delay: 900, text: 'VoiceForge Ready' },
    ];

    stages.forEach(({ progress, delay, text }) => {
      setTimeout(() => {
        setProgress(progress);
        if (progress === 100) {
          setTimeout(() => setLoading(false), 500);
        }
      }, delay);
    });
  }, []);

  // Don't render if already loaded (prevents hydration mismatch)
  if (!mounted) {
    return <>{children}</>;
  }

  return (
    <>
      <AnimatePresence>
        {loading && (
          <motion.div
            initial={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1] }}
            className="fixed inset-0 z-[100] bg-slate-950 flex items-center justify-center"
            style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0 }}
          >
            <div className="w-full max-w-md px-8">
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                className="text-center mb-12"
              >
                <h1 className="text-4xl font-bold text-white mb-2">
                  Voice<span className="text-blue-500">Forge</span>
                </h1>
                <p className="text-slate-500 text-sm">Hyper-Platform 2025.5</p>
              </motion.div>

              <div className="relative h-1 bg-slate-800 rounded-full overflow-hidden mb-4">
                <motion.div
                  className="absolute inset-y-0 left-0 bg-gradient-to-r from-blue-500 to-cyan-400"
                  initial={{ width: 0 }}
                  animate={{ width: `${progress}%` }}
                  transition={{ duration: 0.3, ease: "easeOut" }}
                />
                <motion.div
                  className="absolute inset-y-0 w-20 bg-gradient-to-r from-transparent via-white/20 to-transparent"
                  animate={{ x: [-100, 400] }}
                  transition={{ repeat: Infinity, duration: 1.5, ease: "linear" }}
                />
              </div>

              <motion.p
                key={progress}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="text-center text-sm text-slate-400 font-mono"
              >
                {progress === 100 ? 'Launching...' : `Loading... ${progress}%`}
              </motion.p>

              <div className="flex justify-center gap-2 mt-8">
                {['WebGPU', 'TSL', 'React 19', 'Next.js 16'].map((tech, i) => (
                  <motion.span
                    key={tech}
                    initial={{ opacity: 0, scale: 0 }}
                    animate={{ opacity: progress > (i + 1) * 20 ? 1 : 0.3, scale: 1 }}
                    className="px-2 py-1 bg-slate-900 border border-slate-800 rounded text-[10px] text-slate-500"
                  >
                    {tech}
                  </motion.span>
                ))}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      {children}
    </>
  );
}
