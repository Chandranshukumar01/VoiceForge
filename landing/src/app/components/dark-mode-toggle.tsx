'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Moon, Sun } from 'lucide-react';

export function DarkModeToggle() {
  const [isDark, setIsDark] = useState(true);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    // Check system preference
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      setIsDark(true);
    }
  }, []);

  const toggle = () => {
    setIsDark(!isDark);
    // In a real app, this would toggle the class on document
    document.documentElement.classList.toggle('dark');
  };

  if (!mounted) return null;

  return (
    <motion.button
      className="fixed bottom-6 right-6 z-50 w-12 h-12 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center shadow-lg hover:shadow-xl transition-shadow"
      onClick={toggle}
      whileHover={{ scale: 1.1 }}
      whileTap={{ scale: 0.9 }}
      aria-label="Toggle dark mode"
    >
      <AnimatePresence mode="wait">
        {isDark ? (
          <motion.div
            key="moon"
            initial={{ rotate: -90, opacity: 0 }}
            animate={{ rotate: 0, opacity: 1 }}
            exit={{ rotate: 90, opacity: 0 }}
            transition={{ duration: 0.2 }}
          >
            <Moon className="w-5 h-5 text-blue-400" />
          </motion.div>
        ) : (
          <motion.div
            key="sun"
            initial={{ rotate: 90, opacity: 0 }}
            animate={{ rotate: 0, opacity: 1 }}
            exit={{ rotate: -90, opacity: 0 }}
            transition={{ duration: 0.2 }}
          >
            <Sun className="w-5 h-5 text-yellow-400" />
          </motion.div>
        )}
      </AnimatePresence>
      
      {/* Glow effect */}
      <motion.div
        className="absolute inset-0 rounded-full"
        animate={{
          boxShadow: isDark 
            ? '0 0 20px rgba(59, 130, 246, 0.5)' 
            : '0 0 20px rgba(251, 191, 36, 0.5)'
        }}
        transition={{ duration: 0.3 }}
      />
    </motion.button>
  );
}

// Animated theme background
export function ThemeBackground() {
  const [isDark, setIsDark] = useState(true);

  return (
    <motion.div
      className="fixed inset-0 -z-10 pointer-events-none"
      animate={{
        background: isDark 
          ? 'radial-gradient(ellipse at top, #0f172a 0%, #020617 100%)'
          : 'radial-gradient(ellipse at top, #f8fafc 0%, #e2e8f0 100%)'
      }}
      transition={{ duration: 0.5 }}
    />
  );
}
