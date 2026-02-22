'use client';

import { useRef, useEffect } from 'react';
import { motion, useScroll, useTransform, type MotionValue } from 'framer-motion';
import { Canvas, useFrame } from '@react-three/fiber';
import { Float, Center, Stars } from '@react-three/drei';
import * as THREE from 'three';

interface ScrollAnimatedGroupProps {
  rotateX: MotionValue<number>;
  rotateY: MotionValue<number>;
  scale: MotionValue<number>;
  children: React.ReactNode;
}

function ScrollAnimatedGroup({ rotateX, rotateY, scale, children }: ScrollAnimatedGroupProps) {
  const groupRef = useRef<THREE.Group>(null);
  
  useEffect(() => {
    const unsubscribeX = rotateX.on('change', (v) => {
      if (groupRef.current) groupRef.current.rotation.x = v;
    });
    const unsubscribeY = rotateY.on('change', (v) => {
      if (groupRef.current) groupRef.current.rotation.y = v;
    });
    const unsubscribeScale = scale.on('change', (v) => {
      if (groupRef.current) groupRef.current.scale.setScalar(v);
    });
    
    return () => {
      unsubscribeX();
      unsubscribeY();
      unsubscribeScale();
    };
  }, [rotateX, rotateY, scale]);
  
  return <group ref={groupRef}>{children}</group>;
}

export function Scroll3DSection() {
  const containerRef = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start end", "end start"]
  });
  
  // Multiple transform values for complex animation
  const rotateX = useTransform(scrollYProgress, [0, 1], [0, Math.PI * 2]);
  const rotateY = useTransform(scrollYProgress, [0, 0.5, 1], [0, Math.PI, Math.PI * 2]);
  const scale = useTransform(scrollYProgress, [0, 0.5, 1], [0.5, 1.5, 1]);
  const opacity = useTransform(scrollYProgress, [0, 0.2, 0.8, 1], [0, 1, 1, 0]);
  
  return (
    <div ref={containerRef} className="h-[300vh] relative bg-slate-950">
      <div className="sticky top-0 h-screen overflow-hidden">
        <motion.div style={{ opacity }} className="absolute inset-0">
          <Canvas camera={{ position: [0, 0, 15], fov: 60 }}>
            <ambientLight intensity={0.5} />
            <directionalLight position={[10, 10, 5]} intensity={1.5} color="#3b82f6" />
            <pointLight position={[-10, -10, -10]} intensity={0.5} color="#8b5cf6" />
            
            <Stars radius={50} depth={50} count={1000} factor={4} />
            
            <ScrollAnimatedGroup
              rotateX={rotateX}
              rotateY={rotateY}
              scale={scale}
            >
              <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
                <Center>
                  {/* Replaced Text3D with geometry-based text to avoid font loading issues */}
                  <group>
                    {/* V */}
                    <mesh position={[-3, 0, 0]}>
                      <boxGeometry args={[0.4, 1.5, 0.4]} />
                      <meshStandardMaterial color="#3b82f6" emissive="#1d4ed8" emissiveIntensity={0.5} />
                    </mesh>
                    <mesh position={[-2.2, -0.3, 0]} rotation={[0, 0, -0.3]}>
                      <boxGeometry args={[0.4, 1.2, 0.4]} />
                      <meshStandardMaterial color="#3b82f6" emissive="#1d4ed8" emissiveIntensity={0.5} />
                    </mesh>
                    {/* O */}
                    <mesh position={[-0.8, 0, 0]}>
                      <torusGeometry args={[0.5, 0.15, 8, 16]} />
                      <meshStandardMaterial color="#22d3ee" emissive="#0891b2" emissiveIntensity={0.5} />
                    </mesh>
                    {/* I */}
                    <mesh position={[0.6, 0, 0]}>
                      <boxGeometry args={[0.3, 1.2, 0.3]} />
                      <meshStandardMaterial color="#3b82f6" emissive="#1d4ed8" emissiveIntensity={0.5} />
                    </mesh>
                    {/* C */}
                    <mesh position={[1.8, 0, 0]}>
                      <torusGeometry args={[0.5, 0.15, 8, 16, 4.5]} />
                      <meshStandardMaterial color="#22d3ee" emissive="#0891b2" emissiveIntensity={0.5} />
                    </mesh>
                    {/* E */}
                    <mesh position={[3, 0, 0]}>
                      <boxGeometry args={[0.3, 1.2, 0.3]} />
                      <meshStandardMaterial color="#3b82f6" emissive="#1d4ed8" emissiveIntensity={0.5} />
                    </mesh>
                    <mesh position={[3.4, 0.3, 0]}>
                      <boxGeometry args={[0.6, 0.2, 0.3]} />
                      <meshStandardMaterial color="#3b82f6" emissive="#1d4ed8" emissiveIntensity={0.5} />
                    </mesh>
                    <mesh position={[3.4, -0.3, 0]}>
                      <boxGeometry args={[0.6, 0.2, 0.3]} />
                      <meshStandardMaterial color="#3b82f6" emissive="#1d4ed8" emissiveIntensity={0.5} />
                    </mesh>
                  </group>
                </Center>
              </Float>
              
              {/* Orbiting satellites */}
              {[0, 1, 2].map((i) => (
                <OrbitingSatellite key={i} index={i} />
              ))}
            </ScrollAnimatedGroup>
          </Canvas>
        </motion.div>
        
        {/* Scroll indicator */}
        <motion.div 
          className="absolute bottom-8 left-1/2 -translate-x-1/2 text-white flex flex-col items-center gap-2"
          animate={{ y: [0, 10, 0] }}
          transition={{ repeat: Infinity, duration: 2 }}
        >
          <span className="text-sm text-slate-400">Scroll to explore</span>
          <svg className="w-6 h-6 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
          </svg>
        </motion.div>
        
        {/* Feature cards that appear during scroll */}
        <ScrollFeatures scrollYProgress={scrollYProgress} />
      </div>
    </div>
  );
}

function OrbitingSatellite({ index }: { index: number }) {
  const satelliteRef = useRef<THREE.Group>(null);
  
  useFrame((state) => {
    if (!satelliteRef.current) return;
    const time = state.clock.elapsedTime;
    const radius = 4 + index * 1.5;
    const speed = 0.5 + index * 0.2;
    const angle = time * speed + (index * Math.PI * 2) / 3;
    
    satelliteRef.current.position.x = Math.cos(angle) * radius;
    satelliteRef.current.position.z = Math.sin(angle) * radius;
    satelliteRef.current.position.y = Math.sin(angle * 2) * 0.5;
    satelliteRef.current.rotation.y = -angle;
  });
  
  const colors = ['#10b981', '#f59e0b', '#8b5cf6'];
  const emissiveColors = ['#059669', '#d97706', '#7c3aed'];
  
  return (
    <group ref={satelliteRef}>
      <mesh>
        <boxGeometry args={[0.4, 0.4, 0.4]} />
        <meshStandardMaterial 
          color={colors[index]}
          emissive={emissiveColors[index]}
          emissiveIntensity={0.5}
        />
      </mesh>
      <pointLight intensity={2} distance={5} color={colors[index]} />
    </group>
  );
}

function ScrollFeatures({ scrollYProgress }: { scrollYProgress: MotionValue<number> }) {
  const y1 = useTransform(scrollYProgress, [0.1, 0.3], [100, 0]);
  const y2 = useTransform(scrollYProgress, [0.3, 0.5], [100, 0]);
  const y3 = useTransform(scrollYProgress, [0.5, 0.7], [100, 0]);
  
  const opacity1 = useTransform(scrollYProgress, [0.1, 0.2, 0.3], [0, 1, 0]);
  const opacity2 = useTransform(scrollYProgress, [0.3, 0.4, 0.5], [0, 1, 0]);
  const opacity3 = useTransform(scrollYProgress, [0.5, 0.6, 0.7], [0, 1, 0]);
  
  const features = [
    { y: y1, opacity: opacity1, title: 'STT Engine', desc: '0.73s Whisper Large v3' },
    { y: y2, opacity: opacity2, title: 'TTS Engine', desc: '4.54s Kokoro 82M' },
    { y: y3, opacity: opacity3, title: 'Voice Agent', desc: 'Ollama Llama 3.2 3B' },
  ];
  
  return (
    <div className="absolute inset-0 pointer-events-none flex items-center justify-center">
      {features.map((feature, i) => (
        <motion.div
          key={i}
          style={{ y: feature.y, opacity: feature.opacity }}
          className="absolute bg-slate-900/90 backdrop-blur border border-slate-700 rounded-xl p-6 max-w-sm"
        >
          <h3 className="text-2xl font-bold text-white mb-2">{feature.title}</h3>
          <p className="text-slate-400">{feature.desc}</p>
        </motion.div>
      ))}
    </div>
  );
}
