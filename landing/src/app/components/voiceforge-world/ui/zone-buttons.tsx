'use client';

import { TierType, TIER_CONFIG } from '../utils/tier-config';

interface ZoneButtonsProps {
  onZoneClick: (tier: TierType) => void;
}

export function ZoneButtons({ onZoneClick }: ZoneButtonsProps) {
  return (
    <div className="absolute bottom-6 left-1/2 -translate-x-1/2 flex gap-8">
      {(Object.keys(TIER_CONFIG) as TierType[]).map((key) => {
        const zone = TIER_CONFIG[key];
        return (
          <button
            key={key}
            onClick={() => onZoneClick(key)}
            className="pointer-events-auto px-4 py-2 bg-slate-900/80 backdrop-blur border border-slate-700 rounded-lg text-sm text-slate-300 hover:text-white hover:border-slate-500 transition-all"
          >
            <span style={{ color: zone.color }}>●</span> {zone.title.split(':')[0]}
          </button>
        );
      })}
    </div>
  );
}
