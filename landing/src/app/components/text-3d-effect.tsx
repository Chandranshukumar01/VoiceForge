'use client';

import { useRef, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Center, Float } from '@react-three/drei';
import * as THREE from 'three';

function GeometryTextEffect({ text = 'VOICEFORGE' }: { text?: string }) {
  const groupRef = useRef<THREE.Group>(null);
  
  const gradientMaterial = useMemo(() => {
    return new THREE.ShaderMaterial({
      uniforms: {
        time: { value: 0 },
        color1: { value: new THREE.Color('#60a5fa') },
        color2: { value: new THREE.Color('#22d3ee') },
        color3: { value: new THREE.Color('#a855f7') },
      },
      vertexShader: `
        varying vec2 vUv;
        varying vec3 vPosition;
        uniform float time;
        
        void main() {
          vUv = uv;
          vPosition = position;
          
          vec3 pos = position;
          pos.z += sin(pos.x * 0.5 + time) * 0.1;
          pos.z += cos(pos.y * 0.5 + time * 0.8) * 0.1;
          
          gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
        }
      `,
      fragmentShader: `
        uniform vec3 color1;
        uniform vec3 color2;
        uniform vec3 color3;
        uniform float time;
        varying vec2 vUv;
        varying vec3 vPosition;
        
        void main() {
          float noise = sin(vPosition.x * 2.0 + time) * 0.5 + 0.5;
          vec3 color = mix(color1, color2, vUv.x + noise * 0.2);
          color = mix(color, color3, vUv.y + sin(time * 0.5) * 0.2);
          
          gl_FragColor = vec4(color, 1.0);
        }
      `,
    });
  }, []);

  useFrame((state) => {
    if (gradientMaterial) {
      gradientMaterial.uniforms.time.value = state.clock.elapsedTime;
    }
    if (groupRef.current) {
      groupRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.3) * 0.1;
    }
  });

  // Create geometry-based letters for VOICEFORGE
  const letterSpacing = 0.8;
  const letters = text.split('');

  return (
    <Float
      speed={2}
      rotationIntensity={0.3}
      floatIntensity={0.5}
    >
      <Center>
        <group ref={groupRef}>
          {letters.map((letter, i) => (
            <mesh 
              key={i} 
              position={[(i - letters.length / 2) * letterSpacing, 0, 0]}
            >
              <boxGeometry args={[0.5, 1.2, 0.3]} />
              <primitive object={gradientMaterial} attach="material" />
            </mesh>
          ))}
        </group>
      </Center>
    </Float>
  );
}

export function Text3DScene({ text }: { text?: string }) {
  return (
    <div className="h-[400px] w-full">
      <Canvas camera={{ position: [0, 0, 8], fov: 45 }}>
        <ambientLight intensity={0.8} />
        <directionalLight position={[10, 10, 5]} intensity={1.5} />
        <pointLight position={[-10, -10, -10]} intensity={0.5} color="#a855f7" />
        <GeometryTextEffect text={text} />
      </Canvas>
    </div>
  );
}
