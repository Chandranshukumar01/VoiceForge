'use client';

import { TierType, TIER_CONFIG } from '../utils/tier-config';

interface HUDOverlayProps {
  hfStatus: { online: boolean; latency: number };
}

export function HUDOverlay({ hfStatus }: HUDOverlayProps) {
  return (
    <div className="absolute inset-0 pointer-events-none">
      {/* Top bar */}
      <div className="absolute top-0 left-0 right-0 p-6 flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight">
            VoiceForge <span className="text-blue-500">3D</span>
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Click zones to teleport • Explore 3 deployment tiers
          </p>
        </div>
        
        <div className="bg-slate-900/80 backdrop-blur border border-slate-700 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <div className={`w-2 h-2 rounded-full ${hfStatus.online ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
            <span className="text-sm text-slate-300">
              {hfStatus.online ? `HF Space: ${hfStatus.latency}ms` : 'HF Space: Offline'}
            </span>
          </div>
          <div className="text-xs text-slate-500">
            Click any zone to explore
          </div>
        </div>
      </div>
    </div>
  );
}
