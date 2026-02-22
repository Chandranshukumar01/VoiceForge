'use client';

import { ZoneShell } from './zone-shell';
import { TIER_CONFIG } from '../utils/tier-config';

interface TierLiteZoneProps {
  isActive: boolean;
  onEnter: () => void;
}

export default function TierLiteZone({ isActive, onEnter }: TierLiteZoneProps) {
  return (
    <ZoneShell 
      position={TIER_CONFIG.LITE.position}
      tier="LITE"
      isActive={isActive}
      onEnter={onEnter}
    />
  );
}
