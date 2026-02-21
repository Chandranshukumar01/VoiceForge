'use client';

import { useRef, useState, useEffect, useMemo } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { 
  Environment, 
  Float, 
  ContactShadows,
  Center,
  Sparkles,
  Stars,
  Trail,
  Line
} from '@react-three/drei';
import * as THREE from 'three';
import { useHaptics } from '../hooks/use-haptics';
import { motion } from 'framer-motion';

// Vehicle with audio-reactive material
function VoiceForgeVehicle({ position, onZoneEnter, audioLevel }: any) {
  const vehicleRef = useRef<THREE.Group>(null);
  const trailRef = useRef<any>(null);
  const [hovered, setHovered] = useState(false);
  const { trigger, patterns } = useHaptics();
  
  useFrame((state) => {
    if (!vehicleRef.current) return;
    
    // Physics-based floating
    const time = state.clock.elapsedTime;
    vehicleRef.current.position.y = position[1] + Math.sin(time * 2) * 0.15;
    
    // Smooth rotation toward movement direction
    vehicleRef.current.rotation.x = THREE.MathUtils.lerp(
      vehicleRef.current.rotation.x,
      (state.pointer.y * Math.PI) / 8,
      0.1
    );
    vehicleRef.current.rotation.z = THREE.MathUtils.lerp(
      vehicleRef.current.rotation.z,
      (-state.pointer.x * Math.PI) / 8,
      0.1
    );
    
    // Haptic feedback on sharp turns
    if (Math.abs(state.pointer.x) > 0.8) {
      trigger(patterns.doubleTap);
    }
  });

  return (
    <group ref={vehicleRef} position={position}>
      {/* Main pod body */}
      <mesh
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
        scale={hovered ? 1.15 : 1}
      >
        <capsuleGeometry args={[0.6, 2, 8, 16]} />
        <meshStandardMaterial 
          color="#3b82f6"
          emissive="#3b82f6"
          emissiveIntensity={0.5 + audioLevel * 2}
          metalness={0.8}
          roughness={0.2}
        />
      </mesh>
      
      {/* Voice wave rings - audio reactive */}
      {[0, 1, 2].map((i) => (
        <VoiceWaveRing 
          key={i} 
          index={i} 
          audioLevel={audioLevel}
          radius={1.5 + i * 0.4}
        />
      ))}
      
      {/* Engine trail */}
      <Trail
        ref={trailRef}
        width={0.2}
        length={8}
        color="#60a5fa"
        attenuation={(t) => t * t}
      >
        <mesh position={[0, 0, 1]}>
          <sphereGeometry args={[0.1, 8, 8]} />
          <meshBasicMaterial color="#60a5fa" />
        </mesh>
      </Trail>
      
      {/* Point lights */}
      <pointLight intensity={3} distance={15} color="#3b82f6" position={[0, 0, 0]} />
      <spotLight intensity={2} position={[0, 5, 0]} angle={0.5} penumbra={1} color="#60a5fa" />
    </group>
  );
}

// Audio-reactive voice wave ring
function VoiceWaveRing({ index, audioLevel, radius }: any) {
  const ringRef = useRef<THREE.Mesh>(null);
  
  useFrame((state) => {
    if (!ringRef.current) return;
    
    const time = state.clock.elapsedTime;
    const baseScale = 1 + Math.sin(time * 3 + index) * 0.1;
    const audioScale = 1 + audioLevel * 0.5;
    
    ringRef.current.scale.setScalar(baseScale * audioScale);
    ringRef.current.rotation.z = time * 0.5 + index;
    ringRef.current.rotation.x = Math.sin(time + index) * 0.2;
  });
  
  return (
    <mesh ref={ringRef} rotation={[Math.PI / 2, 0, 0]}>
      <torusGeometry args={[radius, 0.03, 16, 100]} />
      <meshBasicMaterial 
        color="#60a5fa" 
        transparent 
        opacity={0.6 - index * 0.15}
        toneMapped={false}
      />
    </mesh>
  );
}

// Interactive Tier Zone with neural network visualization
function TierZone({ position, tier, title, onEnter, isActive }: any) {
  const groupRef = useRef<THREE.Group>(null);
  const [hovered, setHovered] = useState(false);
  const { trigger, patterns } = useHaptics();
  
  const colors: Record<string, string> = {
    LARGE: '#10b981',
    SMALL: '#f59e0b',
    LITE: '#8b5cf6',
  };
  
  const color = colors[tier] || '#3b82f6';
  
  useFrame((state) => {
    if (!groupRef.current) return;
    
    const time = state.clock.elapsedTime;
    const baseScale = isActive ? 1.3 : hovered ? 1.1 : 1;
    const pulse = isActive ? Math.sin(time * 4) * 0.05 : 0;
    
    groupRef.current.scale.setScalar(baseScale + pulse);
    groupRef.current.rotation.y = time * 0.2;
  });
  
  const handleEnter = () => {
    setHovered(true);
    onEnter(tier);
    trigger(patterns.heartbeat);
  };

  return (
    <group 
      ref={groupRef} 
      position={position}
      onPointerEnter={handleEnter}
      onPointerLeave={() => setHovered(false)}
    >
      {/* Floating platform */}
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[2.5, 2.5, 0.3, 64]} />
        <meshStandardMaterial 
          color={color}
          emissive={color}
          emissiveIntensity={isActive ? 0.8 : 0.3}
          metalness={0.9}
          roughness={0.1}
          toneMapped={false}
        />
      </mesh>
      
      {/* Neon ring */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.2, 0]}>
        <torusGeometry args={[2.6, 0.05, 16, 100]} />
        <meshBasicMaterial color={color} toneMapped={false} />
      </mesh>
      
      {/* 3D Text Label using geometry primitives */}
      <Center position={[0, 3, 0]}>
        <group>
          {/* Simple text representation using boxes */}
          <mesh position={[-0.8, 0, 0]}>
            <boxGeometry args={[0.2, 0.5, 0.1]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.5} toneMapped={false} />
          </mesh>
          <mesh position={[-0.4, 0, 0]}>
            <boxGeometry args={[0.2, 0.5, 0.1]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.5} toneMapped={false} />
          </mesh>
          <mesh position={[0, 0, 0]}>
            <boxGeometry args={[0.2, 0.5, 0.1]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.5} toneMapped={false} />
          </mesh>
          <mesh position={[0.4, 0, 0]}>
            <boxGeometry args={[0.2, 0.5, 0.1]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.5} toneMapped={false} />
          </mesh>
          <mesh position={[0.8, 0, 0]}>
            <boxGeometry args={[0.2, 0.5, 0.1]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.5} toneMapped={false} />
          </mesh>
          <mesh position={[1.2, 0, 0]}>
            <boxGeometry args={[0.2, 0.5, 0.1]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.5} toneMapped={false} />
          </mesh>
        </group>
      </Center>
      
      {/* Particle effects */}
      <Sparkles 
        count={100}
        scale={6}
        size={3}
        speed={0.5}
        color={color}
      />
      
      {/* Neural network nodes */}
      {[...Array(5)].map((_, i) => (
        <NeuralNode 
          key={i} 
          position={[
            Math.cos((i / 5) * Math.PI * 2) * 3,
            1 + Math.sin(i) * 0.5,
            Math.sin((i / 5) * Math.PI * 2) * 3
          ]}
          color={color}
          delay={i * 0.2}
        />
      ))}
    </group>
  );
}

function NeuralNode({ position, color, delay }: any) {
  const nodeRef = useRef<THREE.Mesh>(null);
  
  useFrame((state) => {
    if (!nodeRef.current) return;
    const time = state.clock.elapsedTime;
    nodeRef.current.position.y = position[1] + Math.sin(time * 2 + delay) * 0.2;
  });
  
  return (
    <mesh ref={nodeRef} position={position}>
      <sphereGeometry args={[0.15, 16, 16]} />
      <meshStandardMaterial 
        color={color}
        emissive={color}
        emissiveIntensity={1}
        toneMapped={false}
      />
    </mesh>
  );
}

// Camera follow rig
function CameraRig({ vehiclePosition }: any) {
  const { camera } = useThree();
  
  useFrame(() => {
    const targetX = vehiclePosition[0];
    const targetZ = vehiclePosition[2] + 12;
    const targetY = 8;
    
    camera.position.x = THREE.MathUtils.lerp(camera.position.x, targetX, 0.05);
    camera.position.z = THREE.MathUtils.lerp(camera.position.z, targetZ, 0.05);
    camera.position.y = THREE.MathUtils.lerp(camera.position.y, targetY, 0.05);
    
    camera.lookAt(vehiclePosition[0], 0, vehiclePosition[2]);
  });
  
  return null;
}

// Main World Component
export function VoiceForgeWorld() {
  const [currentTier, setCurrentTier] = useState<string | null>(null);
  const [vehiclePos, setVehiclePos] = useState([0, 1, 8]);
  const [audioLevel, setAudioLevel] = useState(0);
  
  // Audio input simulation
  useEffect(() => {
    const interval = setInterval(() => {
      setAudioLevel(Math.random() * 0.3 + (currentTier ? 0.4 : 0));
    }, 100);
    return () => clearInterval(interval);
  }, [currentTier]);
  
  // Keyboard controls with smooth physics
  useEffect(() => {
    const keys: Record<string, boolean> = {};
    let animationId: number;
    
    const handleKeyDown = (e: KeyboardEvent) => {
      keys[e.key] = true;
    };
    
    const handleKeyUp = (e: KeyboardEvent) => {
      keys[e.key] = false;
    };
    
    const updatePhysics = () => {
      setVehiclePos(prev => {
        const [x, y, z] = prev;
        let newX = x, newZ = z;
        const speed = 0.15;
        
        if (keys['ArrowUp'] || keys['w'] || keys['W']) newZ -= speed;
        if (keys['ArrowDown'] || keys['s'] || keys['S']) newZ += speed;
        if (keys['ArrowLeft'] || keys['a'] || keys['A']) newX -= speed;
        if (keys['ArrowRight'] || keys['d'] || keys['D']) newX += speed;
        
        // Boundaries
        newX = Math.max(-15, Math.min(15, newX));
        newZ = Math.max(-20, Math.min(20, newZ));
        
        return [newX, y, newZ];
      });
      
      animationId = requestAnimationFrame(updatePhysics);
    };
    
    window.addEventListener('keydown', handleKeyDown);
    window.addEventListener('keyup', handleKeyUp);
    updatePhysics();
    
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('keyup', handleKeyUp);
      cancelAnimationFrame(animationId);
    };
  }, []);
  
  // Check proximity to zones
  useEffect(() => {
    const zones: Record<string, number[]> = {
      LARGE: [-8, 0, -5],
      SMALL: [0, 0, -10],
      LITE: [8, 0, -5],
    };
    
    for (const [tier, pos] of Object.entries(zones)) {
      const dist = Math.sqrt(
        Math.pow(vehiclePos[0] - pos[0], 2) + 
        Math.pow(vehiclePos[2] - pos[2], 2)
      );
      if (dist < 4) {
        setCurrentTier(tier);
        return;
      }
    }
    setCurrentTier(null);
  }, [vehiclePos]);

  return (
    <div className="h-screen w-full bg-slate-950 relative overflow-hidden">
      <Canvas
        gl={{ antialias: true, alpha: true }}
        dpr={[1, 2]}
        frameloop="demand"
        camera={{ position: [0, 5, 10], fov: 60 }}
      >
        <Environment preset="city" />
        <ambientLight intensity={0.3} />
        <directionalLight position={[10, 20, 10]} intensity={1.5} />
        
        {/* Starfield */}
        <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
        
        {/* Vehicle */}
        <VoiceForgeVehicle 
          position={vehiclePos} 
          onZoneEnter={setCurrentTier}
          audioLevel={audioLevel}
        />
        
        {/* Tier Zones */}
        <TierZone 
          position={[-8, 0, -5]} 
          tier="LARGE" 
          title="TIER 1"
          isActive={currentTier === 'LARGE'}
          onEnter={setCurrentTier}
        />
        <TierZone 
          position={[0, 0, -10]} 
          tier="SMALL" 
          title="TIER 2"
          isActive={currentTier === 'SMALL'}
          onEnter={setCurrentTier}
        />
        <TierZone 
          position={[8, 0, -5]} 
          tier="LITE" 
          title="TIER 3"
          isActive={currentTier === 'LITE'}
          onEnter={setCurrentTier}
        />
        
        {/* Ground grid with glow */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.5, 0]}>
          <planeGeometry args={[100, 100]} />
          <meshStandardMaterial 
            color="#0f172a"
            emissive="#1e293b"
            emissiveIntensity={0.2}
          />
        </mesh>
        
        <gridHelper 
          args={[100, 50, '#3b82f6', '#1e293b']} 
          position={[0, -0.4, 0]} 
        />
        
        {/* Shadows */}
        <ContactShadows 
          position={[0, -0.5, 0]} 
          opacity={0.4} 
          scale={50} 
          blur={2.5} 
          far={50} 
        />
        
        {/* Camera follow */}
        <CameraRig vehiclePosition={vehiclePos} />
      </Canvas>
      
      {/* HUD Overlay */}
      <div className="absolute inset-0 pointer-events-none">
        {/* Top bar */}
        <div className="absolute top-0 left-0 right-0 p-6 flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold text-white tracking-tight">
              VoiceForge <span className="text-blue-500">3D</span>
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              WASD / Arrows to drive • Hover zones to explore
            </p>
          </div>
          
          <div className="bg-slate-900/80 backdrop-blur border border-slate-700 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <div className={`w-2 h-2 rounded-full ${currentTier ? 'bg-green-500 animate-pulse' : 'bg-slate-500'}`} />
              <span className="text-sm text-slate-300">
                {currentTier ? 'Zone Detected' : 'Exploring...'}
              </span>
            </div>
            <div className="text-xs text-slate-500">
              Pos: [{vehiclePos[0].toFixed(1)}, {vehiclePos[2].toFixed(1)}]
            </div>
          </div>
        </div>
        
        {/* Current tier info */}
        {currentTier && (
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="absolute bottom-24 left-1/2 -translate-x-1/2 bg-slate-900/90 backdrop-blur-xl border border-slate-700 rounded-2xl p-6 max-w-md text-center"
          >
            <h2 className="text-2xl font-bold text-white mb-2">
              {currentTier === 'LARGE' && '🚀 Tier 1: GPU Powerhouse'}
              {currentTier === 'SMALL' && '☁️ Tier 2: Cloud Demo'}
              {currentTier === 'LITE' && '📱 Tier 3: Mobile Edge'}
            </h2>
            <p className="text-slate-300 text-sm">
              {currentTier === 'LARGE' && 'Whisper Large v3 • Ollama Agent • 0.73s inference'}
              {currentTier === 'SMALL' && 'Distil-Whisper CPU • HF Spaces • Instant try'}
              {currentTier === 'LITE' && 'Whisper Tiny • Flutter • Offline capable'}
            </p>
            <button className="mt-4 px-6 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-sm font-medium transition-colors pointer-events-auto">
              {currentTier === 'LARGE' ? 'View Local Setup' : 
               currentTier === 'SMALL' ? 'Try Live Demo' : 
               'Download Mobile App'}
            </button>
          </motion.div>
        )}
        
        {/* Controls hint */}
        <div className="absolute bottom-6 right-6 text-slate-500 text-xs">
          <div className="flex gap-2 items-center">
            <span className="px-2 py-1 bg-slate-800 rounded border border-slate-700">W</span>
            <span className="px-2 py-1 bg-slate-800 rounded border border-slate-700">A</span>
            <span className="px-2 py-1 bg-slate-800 rounded border border-slate-700">S</span>
            <span className="px-2 py-1 bg-slate-800 rounded border border-slate-700">D</span>
            <span className="ml-2">to navigate</span>
          </div>
        </div>
      </div>
    </div>
  );
}
