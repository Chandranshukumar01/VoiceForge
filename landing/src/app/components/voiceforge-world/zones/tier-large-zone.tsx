'use client';

import { ZoneShell } from './zone-shell';
import { TIER_CONFIG } from '../utils/tier-config';

interface TierLargeZoneProps {
  isActive: boolean;
  onEnter: () => void;
}

export default function TierLargeZone({ isActive, onEnter }: TierLargeZoneProps) {
  return (
    <ZoneShell 
      position={TIER_CONFIG.LARGE.position}
      tier="LARGE"
      isActive={isActive}
      onEnter={onEnter}
    />
  );
}
