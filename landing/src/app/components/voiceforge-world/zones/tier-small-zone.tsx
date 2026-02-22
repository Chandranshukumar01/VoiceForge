'use client';

import { ZoneShell } from './zone-shell';
import { TIER_CONFIG } from '../utils/tier-config';

interface TierSmallZoneProps {
  isActive: boolean;
  onEnter: () => void;
}

export default function TierSmallZone({ isActive, onEnter }: TierSmallZoneProps) {
  return (
    <ZoneShell 
      position={TIER_CONFIG.SMALL.position}
      tier="SMALL"
      isActive={isActive}
      onEnter={onEnter}
    />
  );
}
