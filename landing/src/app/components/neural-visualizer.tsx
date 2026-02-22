'use client';

import { useRef, useMemo, useEffect, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { Text, Html, Line } from '@react-three/drei';
import * as THREE from 'three';

interface LayerConfig {
  neurons: number;
  label: string;
}

export function NeuralNetworkVisualizer() {
  const groupRef = useRef<THREE.Group>(null);
  const [activations, setActivations] = useState<number[][]>([]);
  
  const layers: LayerConfig[] = [
    { neurons: 8, label: 'Audio Input' },
    { neurons: 12, label: 'Feature Extraction' },
    { neurons: 16, label: 'Hidden Processing' },
    { neurons: 10, label: 'Context Analysis' },
    { neurons: 6, label: 'Text Output' },
  ];
  
  // Simulate real-time activations
  useEffect(() => {
    const interval = setInterval(() => {
      setActivations(layers.map(layer => 
        Array.from({ length: layer.neurons }, () => Math.random())
      ));
    }, 100);
    return () => clearInterval(interval);
  }, []);
  
  const { nodes, connections } = useMemo(() => {
    const nodes: { position: THREE.Vector3; layer: number; index: number }[] = [];
    const connections: [number, number][] = [];
    
    layers.forEach((layer, layerIdx) => {
      const x = (layerIdx - layers.length / 2) * 4;
      for (let i = 0; i < layer.neurons; i++) {
        const y = (i - layer.neurons / 2) * 0.8;
        nodes.push({ position: new THREE.Vector3(x, y, 0), layer: layerIdx, index: i });
      }
    });
    
    // Create connections between layers
    nodes.forEach((node, i) => {
      if (node.layer < layers.length - 1) {
        const nextLayerNodes = nodes.filter(n => n.layer === node.layer + 1);
        nextLayerNodes.forEach(target => {
          connections.push([i, nodes.indexOf(target)]);
        });
      }
    });
    
    return { nodes, connections };
  }, []);

  return (
    <group ref={groupRef}>
      {/* Layer labels */}
      {layers.map((layer, i) => (
        <Text
          key={i}
          position={[(i - layers.length / 2) * 4, 4, 0]}
          fontSize={0.3}
          color="white"
          anchorX="center"
        >
          {layer.label}
        </Text>
      ))}
      
      {/* Neurons */}
      {nodes.map((node, i) => (
        <Neuron
          key={i}
          position={node.position}
          activation={activations[node.layer]?.[node.index] || 0}
          layer={node.layer}
        />
      ))}
      
      {/* Connections with data flow */}
      {connections.map(([from, to], i) => (
        <DataFlowConnection
          key={i}
          start={nodes[from].position}
          end={nodes[to].position}
          activation={activations[nodes[from].layer]?.[nodes[from].index] || 0}
        />
      ))}
      
      {/* Info panel */}
      <Html position={[0, -5, 0]} center>
        <div className="bg-slate-900/90 backdrop-blur border border-slate-700 rounded-xl p-4 text-center">
          <h3 className="text-white font-semibold mb-2">Neural Activity</h3>
          <div className="flex gap-4 text-xs text-slate-400">
            <span className="flex items-center gap-1">
              <span className="w-2 h-2 rounded-full bg-blue-500" />
              Active
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2 h-2 rounded-full bg-slate-600" />
              Inactive
            </span>
          </div>
        </div>
      </Html>
    </group>
  );
}

function Neuron({ position, activation, layer }: { position: THREE.Vector3Tuple | THREE.Vector3; activation: number; layer: number }) {
  const meshRef = useRef<THREE.Mesh>(null);
  
  const color = new THREE.Color().setHSL(0.6 - layer * 0.1, 0.8, 0.5);
  
  useFrame((state) => {
    if (!meshRef.current) return;
    // Subtle pulse
    const scale = 1 + activation * 0.3 + Math.sin(state.clock.elapsedTime * 3) * 0.05;
    meshRef.current.scale.setScalar(scale);
  });
  
  return (
    <mesh ref={meshRef} position={position}>
      <sphereGeometry args={[0.25, 32, 32]} />
      <meshStandardMaterial 
        color={color}
        emissive={color}
        emissiveIntensity={activation * 2 + 0.2}
        metalness={0.8}
        roughness={0.2}
      />
    </mesh>
  );
}

function DataFlowConnection({ start, end, activation }: { start: THREE.Vector3Tuple | THREE.Vector3; end: THREE.Vector3Tuple | THREE.Vector3; activation: number }) {
  const particleRef = useRef<THREE.Mesh>(null);
  const startV = useMemo(() => start instanceof THREE.Vector3 ? start.clone() : new THREE.Vector3().fromArray(start), [start]);
  const endV = useMemo(() => end instanceof THREE.Vector3 ? end.clone() : new THREE.Vector3().fromArray(end), [end]);

  useFrame((state) => {
    if (!particleRef.current) return;
    const speed = 0.5 + activation * 2;
    const t = (state.clock.elapsedTime * speed) % 1;
    particleRef.current.position.lerpVectors(startV, endV, t);
    particleRef.current.scale.setScalar(0.5 + activation);
  });
  
  const points = useMemo(() => [start, end], [start, end]);

  return (
    <group>
      <Line points={points} color="#475569" lineWidth={1} transparent opacity={0.3} />
      <mesh ref={particleRef} position={start}>
        <sphereGeometry args={[0.08, 16, 16]} />
        <meshBasicMaterial 
          color="#60a5fa" 
          toneMapped={false}
          transparent
          opacity={0.3 + activation * 0.7}
        />
      </mesh>
    </group>
  );
}
