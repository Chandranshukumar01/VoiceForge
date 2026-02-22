'use client';

import { useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

interface VoiceWaveRingProps {
  index: number;
  audioLevel: number;
  radius: number;
}

export function VoiceWaveRing({ index, audioLevel, radius }: VoiceWaveRingProps) {
  const ringRef = useRef<THREE.Mesh>(null);
  
  useFrame((state) => {
    if (!ringRef.current) return;
    
    const time = state.clock.elapsedTime;
    const baseScale = 1 + Math.sin(time * 3 + index) * 0.1;
    const audioScale = 1 + audioLevel * 0.5;
    
    ringRef.current.scale.setScalar(baseScale * audioScale);
    ringRef.current.rotation.z = time * 0.5 + index;
    ringRef.current.rotation.x = Math.sin(time + index) * 0.2;
  });
  
  return (
    <mesh ref={ringRef} rotation={[Math.PI / 2, 0, 0]}>
      <torusGeometry args={[radius, 0.03, 16, 100]} />
      <meshBasicMaterial 
        color="#60a5fa" 
        transparent 
        opacity={0.6 - index * 0.15}
        toneMapped={false}
      />
    </mesh>
  );
}
