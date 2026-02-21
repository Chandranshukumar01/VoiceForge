'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface GlitchTextProps {
  text: string;
  className?: string;
  glitchInterval?: number;
}

export function GlitchText({ 
  text, 
  className = '', 
  glitchInterval = 3000 
}: GlitchTextProps) {
  const [isGlitching, setIsGlitching] = useState(false);
  const [glitchText, setGlitchText] = useState(text);
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789@#$%^&*';

  useEffect(() => {
    const interval = setInterval(() => {
      setIsGlitching(true);
      
      let iterations = 0;
      const maxIterations = 10;
      
      const glitchInterval = setInterval(() => {
        setGlitchText(
          text
            .split('')
            .map((char, index) => {
              if (char === ' ') return ' ';
              if (index < iterations) {
                return text[index];
              }
              return chars[Math.floor(Math.random() * chars.length)];
            })
            .join('')
        );
        
        iterations += 1 / 3;
        
        if (iterations >= maxIterations) {
          clearInterval(glitchInterval);
          setGlitchText(text);
          setIsGlitching(false);
        }
      }, 50);
      
    }, glitchInterval);

    return () => clearInterval(interval);
  }, [text, glitchInterval]);

  return (
    <span className={`relative inline-block ${className}`}>
      {/* Main text */}
      <span className="relative z-10">{glitchText}</span>
      
      {/* Glitch layers */}
      <AnimatePresence>
        {isGlitching && (
          <>
            <motion.span
              className="absolute top-0 left-0 text-red-500 opacity-70 z-0"
              initial={{ x: 0 }}
              animate={{ x: [-2, 2, -2, 0] }}
              exit={{ x: 0 }}
              transition={{ duration: 0.3 }}
              aria-hidden="true"
            >
              {glitchText}
            </motion.span>
            <motion.span
              className="absolute top-0 left-0 text-cyan-500 opacity-70 z-0"
              initial={{ x: 0 }}
              animate={{ x: [2, -2, 2, 0] }}
              exit={{ x: 0 }}
              transition={{ duration: 0.3 }}
              aria-hidden="true"
            >
              {glitchText}
            </motion.span>
          </>
        )}
      </AnimatePresence>
    </span>
  );
}

// Cyberpunk-style glitch with more effects
export function CyberGlitch({ 
  children, 
  className = '' 
}: { 
  children: React.ReactNode; 
  className?: string;
}) {
  return (
    <div className={`relative group ${className}`}>
      <div className="relative z-10">{children}</div>
      
      {/* Scanlines */}
      <div 
        className="absolute inset-0 opacity-0 group-hover:opacity-10 pointer-events-none z-20"
        style={{
          background: 'repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.3) 2px, rgba(0,0,0,0.3) 4px)',
        }}
      />
      
      {/* RGB split on hover */}
      <motion.div
        className="absolute inset-0 text-red-500 opacity-0 group-hover:opacity-50 -z-10"
        whileHover={{ x: -2 }}
        transition={{ duration: 0.1 }}
        aria-hidden="true"
      >
        {children}
      </motion.div>
      <motion.div
        className="absolute inset-0 text-cyan-500 opacity-0 group-hover:opacity-50 -z-10"
        whileHover={{ x: 2 }}
        transition={{ duration: 0.1 }}
        aria-hidden="true"
      >
        {children}
      </motion.div>
    </div>
  );
}
