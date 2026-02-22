'use client';

import { Canvas } from '@react-three/fiber';
import { Environment, ContactShadows } from '@react-three/drei';
import { ReactNode } from 'react';

interface MainCanvasProps {
  children: ReactNode;
}

export function MainCanvas({ children }: MainCanvasProps) {
  return (
    <Canvas
      gl={{ antialias: true, alpha: true }}
      dpr={[1, 1.5]}
      frameloop="demand"
      camera={{ position: [0, 5, 10], fov: 60 }}
    >
      <Environment preset="city" />
      <ambientLight intensity={0.3} />
      <directionalLight position={[10, 20, 10]} intensity={1.5} />
      
      {children}
      
      {/* Shadows */}
      <ContactShadows 
        position={[0, -0.5, 0]} 
        opacity={0.4} 
        scale={50} 
        blur={2.5} 
        far={50} 
      />
    </Canvas>
  );
}
