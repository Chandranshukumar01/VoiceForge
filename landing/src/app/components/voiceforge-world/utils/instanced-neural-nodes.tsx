'use client';

import { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

interface InstancedNeuralNodesProps {
  count?: number;
  color: string;
  positions: [number, number, number][];
}

export function InstancedNeuralNodes({ count = 5, color, positions }: InstancedNeuralNodesProps) {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const dummy = useMemo(() => new THREE.Object3D(), []);
  
  useFrame((state) => {
    if (!meshRef.current) return;
    const time = state.clock.elapsedTime;
    
    positions.forEach((pos, i) => {
      dummy.position.set(
        pos[0], 
        pos[1] + Math.sin(time * 2 + i * 0.2) * 0.2, 
        pos[2]
      );
      dummy.updateMatrix();
      meshRef.current!.setMatrixAt(i, dummy.matrix);
    });
    
    meshRef.current.instanceMatrix.needsUpdate = true;
  });
  
  return (
    <instancedMesh ref={meshRef} args={[undefined, undefined, count]}>
      <sphereGeometry args={[0.15, 16, 16]} />
      <meshStandardMaterial 
        color={color} 
        emissive={color} 
        emissiveIntensity={1}
        toneMapped={false}
      />
    </instancedMesh>
  );
}
