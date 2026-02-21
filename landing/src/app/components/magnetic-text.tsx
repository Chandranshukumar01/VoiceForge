'use client';

import { useRef, useState, ReactNode } from 'react';
import { motion, useMotionValue, useSpring } from 'framer-motion';

interface MagneticTextProps {
  children: ReactNode;
  className?: string;
  strength?: number;
}

export function MagneticText({ children, className = '', strength = 0.3 }: MagneticTextProps) {
  const ref = useRef<HTMLDivElement>(null);
  const [isHovered, setIsHovered] = useState(false);
  
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  
  const springConfig = { damping: 15, stiffness: 150 };
  const springX = useSpring(x, springConfig);
  const springY = useSpring(y, springConfig);

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!ref.current) return;
    
    const rect = ref.current.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    
    const distanceX = e.clientX - centerX;
    const distanceY = e.clientY - centerY;
    
    x.set(distanceX * strength);
    y.set(distanceY * strength);
  };

  const handleMouseLeave = () => {
    setIsHovered(false);
    x.set(0);
    y.set(0);
  };

  return (
    <motion.div
      ref={ref}
      className={`inline-block cursor-pointer ${className}`}
      style={{ x: springX, y: springY }}
      onMouseMove={handleMouseMove}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={handleMouseLeave}
    >
      {children}
    </motion.div>
  );
}

// Magnetic button with particle effect
interface MagneticButtonProps {
  children: ReactNode;
  onClick?: () => void;
  className?: string;
}

export function MagneticButton2({ children, onClick, className = '' }: MagneticButtonProps) {
  const ref = useRef<HTMLButtonElement>(null);
  const [particles, setParticles] = useState<Array<{ id: number; x: number; y: number }>>([]);
  
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const springX = useSpring(x, { damping: 20, stiffness: 300 });
  const springY = useSpring(y, { damping: 20, stiffness: 300 });

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    
    x.set((e.clientX - centerX) * 0.2);
    y.set((e.clientY - centerY) * 0.2);
  };

  const handleMouseLeave = () => {
    x.set(0);
    y.set(0);
  };

  const handleClick = (e: React.MouseEvent) => {
    const rect = ref.current?.getBoundingClientRect();
    if (rect) {
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      
      const newParticles = Array.from({ length: 8 }, (_, i) => ({
        id: Date.now() + i,
        x,
        y,
      }));
      
      setParticles(prev => [...prev, ...newParticles]);
      setTimeout(() => {
        setParticles(prev => prev.filter(p => !newParticles.find(np => np.id === p.id)));
      }, 1000);
    }
    
    onClick?.();
  };

  return (
    <motion.button
      ref={ref}
      className={`relative px-8 py-4 bg-gradient-to-r from-blue-600 to-cyan-600 rounded-xl font-semibold text-white overflow-hidden ${className}`}
      style={{ x: springX, y: springY }}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      onClick={handleClick}
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
    >
      {children}
      
      {/* Particle effects */}
      {particles.map((particle) => (
        <motion.span
          key={particle.id}
          className="absolute w-2 h-2 bg-white rounded-full pointer-events-none"
          style={{ left: particle.x, top: particle.y }}
          initial={{ scale: 1, opacity: 1, x: 0, y: 0 }}
          animate={{ 
            scale: 0, 
            opacity: 0,
            x: (Math.random() - 0.5) * 100,
            y: (Math.random() - 0.5) * 100,
          }}
          transition={{ duration: 0.6 }}
        />
      ))}
    </motion.button>
  );
}

// Magnetic words that attract to cursor
export function MagneticWords({ 
  words, 
  className = '' 
}: { 
  words: string[]; 
  className?: string;
}) {
  return (
    <div className={`flex flex-wrap gap-4 ${className}`}>
      {words.map((word, i) => (
        <MagneticText key={i} strength={0.4}>
          <span className="px-4 py-2 bg-slate-800/50 border border-slate-700 rounded-full text-slate-300 hover:text-white hover:border-blue-500/50 transition-colors">
            {word}
          </span>
        </MagneticText>
      ))}
    </div>
  );
}
