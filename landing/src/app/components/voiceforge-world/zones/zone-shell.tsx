'use client';

import { useRef, useState } from 'react';
import * as THREE from 'three';
import { useFrame } from '@react-three/fiber';
import { Sparkles, Center } from '@react-three/drei';
import { InstancedNeuralNodes } from '../utils/instanced-neural-nodes';
import { TierType, TIER_CONFIG } from '../utils/tier-config';

interface ZoneShellProps {
  position: [number, number, number];
  tier: TierType;
  isActive: boolean;
  onEnter: () => void;
}

export function ZoneShell({ position, tier, isActive, onEnter }: ZoneShellProps) {
  const groupRef = useRef<THREE.Group>(null);
  const [hovered, setHovered] = useState(false);
  
  const color = TIER_CONFIG[tier].color;
  
  useFrame((state) => {
    if (!groupRef.current) return;
    
    const time = state.clock.elapsedTime;
    const baseScale = isActive ? 1.3 : hovered ? 1.1 : 1;
    const pulse = isActive ? Math.sin(time * 4) * 0.05 : 0;
    
    groupRef.current.scale.setScalar(baseScale + pulse);
    groupRef.current.rotation.y = time * 0.2;
  });
  
  const handleEnter = () => {
    setHovered(true);
    onEnter();
  };

  // Generate neural node positions
  const nodePositions: [number, number, number][] = Array.from({ length: 5 }, (_, i) => [
    Math.cos((i / 5) * Math.PI * 2) * 3,
    1 + Math.sin(i) * 0.5,
    Math.sin((i / 5) * Math.PI * 2) * 3,
  ]);

  return (
    <group 
      ref={groupRef} 
      position={position}
      onPointerEnter={handleEnter}
      onPointerLeave={() => setHovered(false)}
    >
      {/* Floating platform */}
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[2.5, 2.5, 0.3, 64]} />
        <meshStandardMaterial 
          color={color}
          emissive={color}
          emissiveIntensity={isActive ? 0.8 : 0.3}
          metalness={0.9}
          roughness={0.1}
          toneMapped={false}
        />
      </mesh>
      
      {/* Neon ring */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.2, 0]}>
        <torusGeometry args={[2.6, 0.05, 16, 100]} />
        <meshBasicMaterial color={color} toneMapped={false} />
      </mesh>
      
      {/* 3D Text Label using geometry primitives */}
      <Center position={[0, 3, 0]}>
        <group>
          {[...Array(6)].map((_, i) => (
            <mesh key={i} position={[-0.8 + i * 0.4, 0, 0]}>
              <boxGeometry args={[0.2, 0.5, 0.1]} />
              <meshStandardMaterial 
                color={color} 
                emissive={color} 
                emissiveIntensity={0.5} 
                toneMapped={false} 
              />
            </mesh>
          ))}
        </group>
      </Center>
      
      {/* Particle effects */}
      <Sparkles 
        count={100}
        scale={6}
        size={3}
        speed={0.5}
        color={color}
      />
      
      {/* Neural network nodes - using InstancedMesh for performance */}
      <InstancedNeuralNodes count={5} color={color} positions={nodePositions} />
    </group>
  );
}
