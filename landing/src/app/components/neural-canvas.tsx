'use client';

import { Canvas } from '@react-three/fiber';
import { NeuralNetworkVisualizer } from './neural-visualizer';

export function NeuralNetworkCanvas() {
  return (
    <Canvas camera={{ position: [0, 0, 20], fov: 50 }}>
      <ambientLight intensity={0.5} />
      <directionalLight position={[10, 10, 5]} intensity={1} />
      <NeuralNetworkVisualizer />
    </Canvas>
  );
}

export default NeuralNetworkCanvas;
