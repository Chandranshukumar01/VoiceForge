'use client';

import { useRef, useEffect, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

const FFT_SIZE = 256;
const BIN_COUNT = FFT_SIZE / 2;

export function WebGPUAudioVisualizer() {
  const meshRef = useRef<THREE.Mesh>(null);
  const [audioData, setAudioData] = useState<Float32Array>(new Float32Array(BIN_COUNT).fill(0));
  
  // Setup audio
  useEffect(() => {
    let audioContext: AudioContext | null = null;
    let analyser: AnalyserNode | null = null;
    let animationId: number;
    
    const setupAudio = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
        analyser = audioContext.createAnalyser();
        analyser.fftSize = FFT_SIZE;
        
        const source = audioContext.createMediaStreamSource(stream);
        source.connect(analyser);
        
        const dataArray = new Uint8Array(analyser.frequencyBinCount);
        
        const updateAudio = () => {
          analyser!.getByteFrequencyData(dataArray);
          const newData = new Float32Array(BIN_COUNT);
          for (let i = 0; i < BIN_COUNT; i++) {
            newData[i] = dataArray[i] / 255.0;
          }
          setAudioData(newData);
          animationId = requestAnimationFrame(updateAudio);
        };
        
        updateAudio();
      } catch (err) {
        // Audio access denied, using simulated data (silent in production)
        // Simulation fallback
        const simulate = () => {
          const newData = new Float32Array(BIN_COUNT);
          for (let i = 0; i < BIN_COUNT; i++) {
            newData[i] = Math.random() * 0.5 + Math.sin(Date.now() * 0.001 + i * 0.1) * 0.3;
          }
          setAudioData(newData);
          animationId = requestAnimationFrame(simulate);
        };
        simulate();
      }
    };
    
    setupAudio();
    
    return () => {
      if (animationId) cancelAnimationFrame(animationId);
      if (audioContext) audioContext.close();
    };
  }, []);

  return (
    <group>
      {/* Audio-reactive mesh */}
      <AudioWaveformMesh audioData={audioData} />
      
      {/* Connecting lines */}
      <AudioWaveformLines audioData={audioData} />
    </group>
  );
}

function AudioWaveformMesh({ audioData }: { audioData: Float32Array }) {
  const meshRef = useRef<THREE.Mesh>(null);
  
  useFrame((state) => {
    if (!meshRef.current) return;
    
    const positions = meshRef.current.geometry.attributes.position.array as Float32Array;
    const time = state.clock.elapsedTime;
    
    // Procedural wave animation with audio reactivity
    for (let i = 0; i < positions.length / 3; i++) {
      const x = positions[i * 3];
      const z = positions[i * 3 + 2];
      const audioIndex = Math.floor((i / (positions.length / 3)) * BIN_COUNT) % BIN_COUNT;
      const audioValue = audioData[audioIndex] || 0;
      
      positions[i * 3 + 1] = Math.sin(x * 0.5 + time) * Math.cos(z * 0.5 + time) * 2 + audioValue * 4;
    }
    
    meshRef.current.geometry.attributes.position.needsUpdate = true;
  });
  
  return (
    <mesh ref={meshRef} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[20, 20, 64, 64]} />
      <meshStandardMaterial 
        color="#1e40af"
        emissive="#3b82f6"
        emissiveIntensity={0.5}
        wireframe
      />
    </mesh>
  );
}

function AudioWaveformLines({ audioData }: { audioData: Float32Array }) {
  const lineRef = useRef<THREE.Line>(null);
  const [geometry] = useState(() => {
    const geo = new THREE.BufferGeometry();
    const positions = new Float32Array(BIN_COUNT * 3);
    for (let i = 0; i < BIN_COUNT; i++) {
      const angle = (i / BIN_COUNT) * Math.PI * 2;
      positions[i * 3] = Math.cos(angle) * 5;
      positions[i * 3 + 1] = 0;
      positions[i * 3 + 2] = Math.sin(angle) * 5;
    }
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    return geo;
  });
  
  useFrame(() => {
    if (!lineRef.current) return;
    
    const positions = lineRef.current.geometry.attributes.position.array as Float32Array;
    
    for (let i = 0; i < BIN_COUNT; i++) {
      const angle = (i / BIN_COUNT) * Math.PI * 2;
      const radius = 5 + audioData[i] * 3;
      positions[i * 3] = Math.cos(angle) * radius;
      positions[i * 3 + 1] = audioData[i] * 4;
      positions[i * 3 + 2] = Math.sin(angle) * radius;
    }
    
    lineRef.current.geometry.attributes.position.needsUpdate = true;
  });
  
  return (
    <primitive object={new THREE.Line(geometry, new THREE.LineBasicMaterial({ color: '#3b82f6', toneMapped: false }))} ref={lineRef} />
  );
}
