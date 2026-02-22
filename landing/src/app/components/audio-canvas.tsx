'use client';

import { Canvas } from '@react-three/fiber';
import { WebGPUAudioVisualizer } from './audio-visualizer-webgpu';

export function AudioCanvas() {
  return (
    <Canvas>
      <WebGPUAudioVisualizer />
    </Canvas>
  );
}

export default AudioCanvas;
