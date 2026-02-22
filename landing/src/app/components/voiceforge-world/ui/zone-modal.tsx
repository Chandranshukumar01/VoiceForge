'use client';

import { useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { TierType, TIER_CONFIG, TIER_FEATURES } from '../utils/tier-config';

interface ZoneModalProps {
  currentTier: TierType;
  hfStatus: { online: boolean; latency: number };
  onReset: () => void;
}

const FOCUSABLE = 'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])';

export function ZoneModal({ currentTier, hfStatus, onReset }: ZoneModalProps) {
  const config = TIER_CONFIG[currentTier];
  const features = TIER_FEATURES[currentTier];
  const dialogRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = dialogRef.current;
    if (!el) return;
    const focusable = el.querySelectorAll<HTMLElement>(FOCUSABLE);
    const first = focusable[0];
    if (first) first.focus();

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onReset();
        return;
      }
      if (e.key !== 'Tab' || !el.contains(document.activeElement)) return;
      const list = Array.from(focusable);
      const idx = list.indexOf(document.activeElement as HTMLElement);
      if (idx === -1) return;
      if (e.shiftKey) {
        if (idx === 0) {
          e.preventDefault();
          list[list.length - 1]?.focus();
        }
      } else {
        if (idx === list.length - 1) {
          e.preventDefault();
          list[0]?.focus();
        }
      }
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [onReset]);

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className="absolute inset-0 flex items-center justify-center pointer-events-auto bg-black/50 backdrop-blur-sm"
      onClick={(e) => e.target === e.currentTarget && onReset()}
    >
      <div
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="zone-modal-title"
        className="bg-slate-900 border border-slate-700 rounded-2xl p-8 max-w-lg w-full mx-4 shadow-2xl"
      >
        <div className="flex items-center gap-3 mb-4">
          <div
            className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl"
            style={{ backgroundColor: config.color + '20' }}
          >
            {config.icon}
          </div>
          <div>
            <h2 id="zone-modal-title" className="text-2xl font-bold text-white">{config.title}</h2>
            <p className="text-slate-400 text-sm">{config.subtitle}</p>
          </div>
        </div>
        
        <div className="space-y-3 mb-6">
          {features.map((feature, i) => (
            <div key={i} className="flex items-center gap-2 text-slate-300">
              <span className="text-green-400">✓</span> 
              {feature.includes('latency') && currentTier === 'SMALL' && hfStatus.online 
                ? `${hfStatus.latency}ms latency` 
                : feature}
            </div>
          ))}
        </div>
        
        <div className="flex gap-3">
          {currentTier === 'SMALL' && hfStatus.online && (
            <button 
              className="flex-1 px-6 py-3 bg-orange-500 hover:bg-orange-400 text-white rounded-lg font-medium transition-colors"
              onClick={() => window.dispatchEvent(new CustomEvent('openVoiceDemo'))}
            >
              Try Live Voice Demo
            </button>
          )}
          <button 
            className="px-6 py-3 bg-slate-700 hover:bg-slate-600 text-white rounded-lg font-medium transition-colors"
            onClick={onReset}
          >
            Back to Overview
          </button>
        </div>
      </div>
    </motion.div>
  );
}
