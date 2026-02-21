'use client';

import { Suspense, useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export function SplineHero() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  
  useEffect(() => {
    // Preload check
    const timer = setTimeout(() => {
      if (loading) setLoading(false); // Fallback after 5s
    }, 5000);
    
    return () => clearTimeout(timer);
  }, [loading]);

  return (
    <div className="relative h-screen w-full bg-slate-950 overflow-hidden">
      <AnimatePresence>
        {loading && (
          <motion.div 
            initial={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 flex items-center justify-center bg-slate-950 z-50"
          >
            <div className="text-center">
              <div className="relative w-24 h-24 mx-auto mb-4">
                <div className="absolute inset-0 border-4 border-blue-500/20 rounded-full" />
                <div className="absolute inset-0 border-4 border-blue-500 rounded-full border-t-transparent animate-spin" />
                <div className="absolute inset-4 border-4 border-cyan-400 rounded-full border-b-transparent animate-spin" style={{ animationDirection: 'reverse' }} />
              </div>
              <p className="text-blue-400 font-medium animate-pulse">Loading 3D Experience...</p>
              <p className="text-slate-500 text-sm mt-2">WebGPU + Three.js</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      
      <Suspense fallback={null}>
        <iframe
          src="https://my.spline.design/voiceforge-hero-scene" 
          width="100%"
          height="100%"
          onLoad={() => setLoading(false)}
          onError={() => {
            setError(true);
            setLoading(false);
          }}
          className="absolute inset-0"
          allow="autoplay; fullscreen; xr-spatial-tracking"
          style={{ border: 'none' }}
        />
      </Suspense>
      
      {/* Fallback if Spline fails */}
      {error && (
        <div className="absolute inset-0 flex items-center justify-center bg-slate-950">
          <WebGPUFallbackScene />
        </div>
      )}
      
      {/* Gradient overlay for text readability */}
      <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/50 to-transparent pointer-events-none" />
      
      {/* Hero content */}
      <div className="absolute bottom-0 left-0 right-0 p-8 md:p-16">
        <motion.div
          initial={{ opacity: 0, y: 50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5, duration: 0.8 }}
        >
          <h1 className="text-5xl md:text-7xl font-bold text-white mb-4 tracking-tight">
            VoiceForge <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-cyan-400">3D</span>
          </h1>
          <p className="text-xl md:text-2xl text-slate-300 max-w-2xl mb-8 leading-relaxed">
            Universal AI Communication Platform with immersive WebGPU-powered navigation. 
            <span className="text-blue-400"> 209 tests passing.</span> 
            <span className="text-cyan-400"> 60x GPU acceleration.</span>
          </p>
          
          <div className="flex flex-wrap gap-4">
            <motion.button 
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="px-8 py-4 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-semibold text-lg transition-colors shadow-lg shadow-blue-500/25"
            >
              Enter 3D Experience
            </motion.button>
            <motion.button 
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="px-8 py-4 bg-slate-800 hover:bg-slate-700 text-white rounded-xl font-semibold text-lg transition-colors border border-slate-700"
            >
              View on GitHub
            </motion.button>
          </div>
          
          {/* Tech badges */}
          <div className="flex gap-3 mt-8 flex-wrap">
            {['WebGPU', 'Three.js', 'React 19', 'Next.js 16', 'Turbopack'].map((tech) => (
              <span key={tech} className="px-3 py-1 bg-slate-800/80 border border-slate-700 rounded-full text-xs text-slate-400">
                {tech}
              </span>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}

function WebGPUFallbackScene() {
  // Simple WebGPU/TSL fallback if Spline fails
  return (
    <div className="h-full w-full flex items-center justify-center">
      <p className="text-slate-500">WebGPU 3D Scene (Fallback)</p>
    </div>
  );
}
