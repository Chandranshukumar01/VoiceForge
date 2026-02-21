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

// Camera controller with smooth animations
function CameraController({ targetPosition, isAnimating }: { targetPosition: number[]; isAnimating: boolean }) {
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

// Main World Component
export function VoiceForgeWorld() {
  const [currentTier, setCurrentTier] = useState<string | null>(null);
  const [cameraTarget, setCameraTarget] = useState<number[] | null>(null);
  const [isTeleporting, setIsTeleporting] = useState(false);
  const [showZoneModal, setShowZoneModal] = useState(false);
  const [hfStatus, setHfStatus] = useState({ online: true, latency: 45 });
  
  const zones: Record<string, { position: number[]; title: string; color: string }> = {
    LARGE: { position: [-8, 0, -5], title: 'Tier 1: GPU Powerhouse', color: '#10b981' },
    SMALL: { position: [0, 0, -10], title: 'Tier 2: HF Space Demo', color: '#f59e0b' },
    LITE: { position: [8, 0, -5], title: 'Tier 3: Mobile Edge', color: '#8b5cf6' },
  };

  // Check HF Space status
  useEffect(() => {
    const checkStatus = async () => {
      try {
        const start = performance.now();
        const response = await fetch('https://lordofgaming-voiceforge-demo.hf.space/health', { 
          method: 'HEAD',
          mode: 'no-cors'
        });
        const latency = Math.round(performance.now() - start);
        setHfStatus({ online: true, latency });
      } catch {
        setHfStatus({ online: false, latency: 0 });
      }
    };
    checkStatus();
    const interval = setInterval(checkStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleZoneClick = (tier: string) => {
    const zone = zones[tier];
    if (!zone) return;
    
    setCurrentTier(tier);
    setCameraTarget(zone.position);
    setIsTeleporting(true);
    setShowZoneModal(true);
    
    // Reset teleporting flag after animation
    setTimeout(() => setIsTeleporting(false), 1500);
  };

  const resetView = () => {
    setCameraTarget([0, 0, 0]);
    setIsTeleporting(true);
    setShowZoneModal(false);
    setCurrentTier(null);
    setTimeout(() => setIsTeleporting(false), 1500);
  };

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
        
        {/* Tier Zones - Click to teleport */}
        <TierZone 
          position={[-8, 0, -5]} 
          tier="LARGE" 
          title="TIER 1"
          isActive={currentTier === 'LARGE'}
          onEnter={() => handleZoneClick('LARGE')}
        />
        <TierZone 
          position={[0, 0, -10]} 
          tier="SMALL" 
          title="TIER 2"
          isActive={currentTier === 'SMALL'}
          onEnter={() => handleZoneClick('SMALL')}
        />
        <TierZone 
          position={[8, 0, -5]} 
          tier="LITE" 
          title="TIER 3"
          isActive={currentTier === 'LITE'}
          onEnter={() => handleZoneClick('LITE')}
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
        
        {/* Camera controller */}
        <CameraController 
          targetPosition={cameraTarget || [0, 0, 0]} 
          isAnimating={isTeleporting} 
        />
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
              Click zones to teleport • Explore 3 deployment tiers
            </p>
          </div>
          
          <div className="bg-slate-900/80 backdrop-blur border border-slate-700 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <div className={`w-2 h-2 rounded-full ${hfStatus.online ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
              <span className="text-sm text-slate-300">
                {hfStatus.online ? `HF Space: ${hfStatus.latency}ms` : 'HF Space: Offline'}
              </span>
            </div>
            <div className="text-xs text-slate-500">
              Click any zone to explore
            </div>
          </div>
        </div>
        
        {/* Zone Modal */}
        {showZoneModal && currentTier && (
          <motion.div 
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="absolute inset-0 flex items-center justify-center pointer-events-auto bg-black/50 backdrop-blur-sm"
            onClick={(e) => e.target === e.currentTarget && resetView()}
          >
            <div className="bg-slate-900 border border-slate-700 rounded-2xl p-8 max-w-lg w-full mx-4 shadow-2xl">
              <div className="flex items-center gap-3 mb-4">
                <div 
                  className="w-12 h-12 rounded-xl flex items-center justify-center text-2xl"
                  style={{ backgroundColor: zones[currentTier].color + '20' }}
                >
                  {currentTier === 'LARGE' && '🚀'}
                  {currentTier === 'SMALL' && '☁️'}
                  {currentTier === 'LITE' && '📱'}
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-white">{zones[currentTier].title}</h2>
                  <p className="text-slate-400 text-sm">
                    {currentTier === 'LARGE' && 'Local GPU Deployment'}
                    {currentTier === 'SMALL' && 'Hugging Face Space Cloud'}
                    {currentTier === 'LITE' && 'Mobile Flutter App'}
                  </p>
                </div>
              </div>
              
              <div className="space-y-3 mb-6">
                {currentTier === 'LARGE' && (
                  <>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Whisper Large v3 model
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Ollama Voice Agent (Llama 3.2)
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> 0.73s inference latency
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> 209 tests passing
                    </div>
                  </>
                )}
                {currentTier === 'SMALL' && (
                  <>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Live HF Space deployment
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Try voice demo instantly
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Real-time transcription + emotion
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> {hfStatus.online ? `${hfStatus.latency}ms latency` : 'Checking status...'}
                    </div>
                  </>
                )}
                {currentTier === 'LITE' && (
                  <>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Flutter cross-platform app
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Whisper Tiny optimized
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> Offline capable
                    </div>
                    <div className="flex items-center gap-2 text-slate-300">
                      <span className="text-green-400">✓</span> &lt; 50MB APK size
                    </div>
                  </>
                )}
              </div>
              
              <div className="flex gap-3">
                {currentTier === 'SMALL' && hfStatus.online && (
                  <button 
                    className="flex-1 px-6 py-3 bg-orange-500 hover:bg-orange-400 text-white rounded-lg font-medium transition-colors"
                    onClick={() => window.dispatchEvent(new CustomEvent('openVoiceDemo'))}
                  >
                    Try Live Voice Demo
                  </button>
                )}
                <button 
                  className="px-6 py-3 bg-slate-700 hover:bg-slate-600 text-white rounded-lg font-medium transition-colors"
                  onClick={resetView}
                >
                  Back to Overview
                </button>
              </div>
            </div>
          </motion.div>
        )}
        
        {/* Zone labels */}
        {!showZoneModal && (
          <div className="absolute bottom-6 left-1/2 -translate-x-1/2 flex gap-8">
            {Object.entries(zones).map(([key, zone]) => (
              <button
                key={key}
                onClick={() => handleZoneClick(key)}
                className="pointer-events-auto px-4 py-2 bg-slate-900/80 backdrop-blur border border-slate-700 rounded-lg text-sm text-slate-300 hover:text-white hover:border-slate-500 transition-all"
              >
                <span style={{ color: zone.color }}>●</span> {zone.title.split(':')[0]}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
