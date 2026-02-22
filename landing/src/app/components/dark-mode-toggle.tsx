'use client';

import { useEffect, useState } from 'react';
import { Moon, Sun } from 'lucide-react';

export function DarkModeToggle() {
  const [isDark, setIsDark] = useState(true);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    const root = document.documentElement;
    const dark = root.classList.contains('dark');
    setIsDark(dark);
  }, []);

  const applyTheme = (dark: boolean) => {
    const root = document.documentElement;
    if (dark) {
      root.classList.add('dark');
      root.classList.remove('light');
    } else {
      root.classList.add('light');
      root.classList.remove('dark');
    }
    try {
      if (typeof localStorage !== 'undefined') localStorage.setItem('theme', dark ? 'dark' : 'light');
    } catch {
      // ignore
    }
  };

  const toggleTheme = () => {
    const newIsDark = !isDark;
    setIsDark(newIsDark);
    applyTheme(newIsDark);
  };

  if (!mounted) {
    return (
      <div
        className="fixed top-4 right-4 z-50 h-10 w-10 rounded-full bg-slate-900/80 backdrop-blur border border-slate-700"
        aria-hidden
      />
    );
  }

  return (
    <button
      type="button"
      onClick={toggleTheme}
      className="fixed top-4 right-4 z-50 w-10 h-10 bg-slate-900/80 dark:bg-slate-900/80 bg-white/80 backdrop-blur border border-slate-700 dark:border-slate-700 border-gray-300 rounded-full flex items-center justify-center hover:bg-slate-800 dark:hover:bg-slate-800 hover:bg-gray-100 transition-colors"
      title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
      aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
    >
      {isDark ? (
        <Sun className="w-4 h-4 text-yellow-400" aria-hidden />
      ) : (
        <Moon className="w-4 h-4 text-slate-600" aria-hidden />
      )}
    </button>
  );
}
