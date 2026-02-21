'use client';

import { Canvas, useThree } from '@react-three/fiber';
import { Suspense, useEffect, useState } from 'react';
import * as THREE from 'three';

// WebGPU detection and fallback
function WebGPUDetector({ children }: { children: React.ReactNode }) {
  const [supported, setSupported] = useState<boolean | null>(null);
  
  useEffect(() => {
    const checkWebGPU = async () => {
      if (typeof window !== 'undefined') {
        try {
          const adapter = await (navigator as any).gpu?.requestAdapter();
          setSupported(!!adapter);
        } catch {
          setSupported(false);
        }
      }
    };
    checkWebGPU();
  }, []);
  
  if (supported === null) return <div className="h-screen bg-slate-950" />;
  
  return (
    <>
      {supported ? (
        <WebGPUCanvas>{children}</WebGPUCanvas>
      ) : (
        <WebGLFallback>{children}</WebGLFallback>
      )}
    </>
  );
}

function WebGPUCanvas({ children }: { children: React.ReactNode }) {
  return (
    <Canvas
      gl={{ antialias: true, alpha: true }}
      dpr={[1, 2]}
      frameloop="demand"
      camera={{ position: [0, 5, 10], fov: 60 }}
    >
      {children}
    </Canvas>
  );
}

function WebGLFallback({ children }: { children: React.ReactNode }) {
  return (
    <Canvas
      gl={{ antialias: true, alpha: true }}
      dpr={[1, 1.5]}
      frameloop="demand"
      camera={{ position: [0, 5, 10], fov: 60 }}
    >
      {children}
    </Canvas>
  );
}

export { WebGPUDetector, WebGPUCanvas, WebGLFallback };
