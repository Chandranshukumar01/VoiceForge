'use client';

import { useState, useEffect } from 'react';
import { MainCanvas } from './canvas/main-canvas';
import { CameraController } from './canvas/camera-controller';
import { ZoneShell } from './zones/zone-shell';
import { Starfield } from './effects/starfield';
import { GroundGrid } from './effects/ground-grid';
import { HUDOverlay } from './ui/hud-overlay';
import { ZoneModal } from './ui/zone-modal';
import { ZoneButtons } from './ui/zone-buttons';
import { useHFStatus } from './hooks/use-hf-status';
import { TierType, TIER_CONFIG } from './utils/tier-config';

export function VoiceForgeWorld() {
  const [currentTier, setCurrentTier] = useState<TierType | null>(null);
  const [cameraTarget, setCameraTarget] = useState<number[] | null>(null);
  const [isTeleporting, setIsTeleporting] = useState(false);
  const [showZoneModal, setShowZoneModal] = useState(false);
  const hfStatus = useHFStatus();

  const handleZoneClick = (tier: TierType) => {
    const zone = TIER_CONFIG[tier];
    if (!zone) return;
    
    setCurrentTier(tier);
    setCameraTarget(zone.position);
    setIsTeleporting(true);
    setShowZoneModal(true);
    
    setTimeout(() => setIsTeleporting(false), 1500);
  };

  const resetView = () => {
    setCameraTarget([0, 0, 0]);
    setIsTeleporting(true);
    setShowZoneModal(false);
    setCurrentTier(null);
    setTimeout(() => setIsTeleporting(false), 1500);
  };

  return (
    <div className="h-screen w-full bg-slate-950 relative overflow-hidden">
      <MainCanvas>
        <Starfield />
        
        {/* Tier Zones */}
        {(Object.keys(TIER_CONFIG) as TierType[]).map((tier) => (
          <ZoneShell 
            key={tier}
            position={TIER_CONFIG[tier].position}
            tier={tier}
            isActive={currentTier === tier}
            onEnter={() => handleZoneClick(tier)}
          />
        ))}
        
        <GroundGrid />
        
        <CameraController 
          targetPosition={cameraTarget || [0, 0, 0]} 
          isAnimating={isTeleporting} 
        />
      </MainCanvas>
      
      {/* HUD Overlay */}
      <HUDOverlay hfStatus={hfStatus} />
      
      {/* Zone Modal */}
      {showZoneModal && currentTier && (
        <ZoneModal 
          currentTier={currentTier}
          hfStatus={hfStatus}
          onReset={resetView}
        />
      )}
      
      {/* Zone Buttons */}
      {!showZoneModal && (
        <ZoneButtons onZoneClick={handleZoneClick} />
      )}
    </div>
  );
}

export default VoiceForgeWorld;
