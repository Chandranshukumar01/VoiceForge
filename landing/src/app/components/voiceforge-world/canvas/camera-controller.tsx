'use client';

import { useRef, useEffect } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import * as THREE from 'three';

interface CameraControllerProps {
  targetPosition: number[];
  isAnimating: boolean;
}

export function CameraController({ targetPosition, isAnimating }: CameraControllerProps) {
  const { camera } = useThree();
  const startPosition = useRef<THREE.Vector3 | null>(null);
  const startTime = useRef<number>(0);
  const duration = 1500; // ms

  useFrame((state) => {
    if (!isAnimating || !startPosition.current) return;

    const elapsed = state.clock.elapsedTime * 1000 - startTime.current;
    const progress = Math.min(elapsed / duration, 1);
    
    // Easing function (easeOutCubic)
    const ease = 1 - Math.pow(1 - progress, 3);
    
    camera.position.x = THREE.MathUtils.lerp(startPosition.current.x, targetPosition[0], ease);
    camera.position.y = THREE.MathUtils.lerp(startPosition.current.y, targetPosition[1] + 8, ease);
    camera.position.z = THREE.MathUtils.lerp(startPosition.current.z, targetPosition[2] + 12, ease);
    
    camera.lookAt(targetPosition[0], 0, targetPosition[2]);
    
    if (progress >= 1) {
      startPosition.current = null;
    }
  });

  useEffect(() => {
    if (isAnimating) {
      startPosition.current = camera.position.clone();
      startTime.current = performance.now();
    }
  }, [isAnimating, targetPosition, camera]);

  return null;
}
