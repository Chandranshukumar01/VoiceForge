'use client';

import { useRef, useState, ReactNode } from 'react';
import { motion, useMotionTemplate, useMotionValue, useSpring } from 'framer-motion';

interface SpotlightCardProps {
  children: ReactNode;
  className?: string;
  size?: number;
}

export function SpotlightCard({ children, className = '', size = 200 }: SpotlightCardProps) {
  const ref = useRef<HTMLDivElement>(null);
  const [isHovered, setIsHovered] = useState(false);
  
  const mouseX = useMotionValue(0);
  const mouseY = useMotionValue(0);
  
  const background = useMotionTemplate`radial-gradient(${size}px circle at ${mouseX}px ${mouseY}px, rgba(59, 130, 246, 0.15), transparent 80%)`;
  
  const handleMouseMove = (e: React.MouseEvent) => {
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    mouseX.set(e.clientX - rect.left);
    mouseY.set(e.clientY - rect.top);
  };

  return (
    <motion.div
      ref={ref}
      className={`relative overflow-hidden rounded-2xl bg-slate-900/50 border border-slate-800 ${className}`}
      onMouseMove={handleMouseMove}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      whileHover={{ scale: 1.02 }}
      transition={{ duration: 0.2 }}
    >
      <motion.div
        className="absolute inset-0 pointer-events-none"
        style={{ background }}
      />
      
      {/* Border glow effect */}
      <motion.div
        className="absolute inset-0 rounded-2xl pointer-events-none"
        style={{
          background: useMotionTemplate`radial-gradient(${size / 2}px circle at ${mouseX}px ${mouseY}px, rgba(59, 130, 246, 0.4), transparent 100%)`,
          maskImage: 'linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0)',
          maskComposite: 'xor',
          WebkitMaskComposite: 'xor',
          padding: '1px',
        }}
      />
      
      <div className="relative z-10 p-6">
        {children}
      </div>
    </motion.div>
  );
}

// Spotlight grid with multiple cards
interface SpotlightGridProps {
  items: Array<{
    title: string;
    description: string;
    icon: ReactNode;
  }>;
  className?: string;
}

export function SpotlightGrid({ items, className = '' }: SpotlightGridProps) {
  return (
    <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 ${className}`}>
      {items.map((item, i) => (
        <SpotlightCard key={i}>
          <div className="flex items-start gap-4">
            <div className="p-3 rounded-xl bg-slate-800 text-blue-400">
              {item.icon}
            </div>
            <div>
              <h3 className="text-lg font-semibold text-white mb-1">{item.title}</h3>
              <p className="text-sm text-slate-400">{item.description}</p>
            </div>
          </div>
        </SpotlightCard>
      ))}
    </div>
  );
}
