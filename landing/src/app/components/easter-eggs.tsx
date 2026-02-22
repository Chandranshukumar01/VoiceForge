'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useHaptics } from '../hooks/use-haptics';

export function EasterEggs() {
  const [konami, setKonami] = useState(false);
  const [secretCode, setSecretCode] = useState<string[]>([]);
  const { trigger, patterns } = useHaptics();

  const KONAMI = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const newCode = [...secretCode, e.key];
      if (newCode.length > 10) newCode.shift();
      
      setSecretCode(newCode);
      
      if (newCode.join(',') === KONAMI.join(',')) {
        setKonami(true);
        trigger(patterns.success);
        setTimeout(() => setKonami(false), 5000);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [secretCode, trigger, patterns]);

  useEffect(() => {
    if (typeof window === 'undefined' || !('webkitSpeechRecognition' in window)) return;
    
    const Recognition = window.webkitSpeechRecognition;
    if (!Recognition) return;
    const recognition = new Recognition();
    recognition.continuous = true;
    recognition.onresult = (event: { results: unknown }) => {
      const results = event.results as { length: number; [index: number]: { [index: number]: { transcript: string } } };
      const transcript = results[results.length - 1][0].transcript.toLowerCase();
      if (transcript.includes('voiceforge')) {
        trigger(patterns.heartbeat);
      }
    };
    
    try {
      recognition.start();
    } catch (e) {}
    
    return () => recognition.stop();
  }, [trigger, patterns]);

  return (
    <AnimatePresence>
      {konami && (
        <motion.div
          initial={{ opacity: 0, scale: 0 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/90 backdrop-blur pointer-events-none"
        >
          <div className="text-center">
            <h2 className="text-6xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 via-cyan-400 to-purple-500 animate-pulse">
              🎮 GOD MODE ACTIVATED
            </h2>
            <p className="text-slate-400 mt-4">You found the secret! 209 tests passing at 2x speed.</p>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
