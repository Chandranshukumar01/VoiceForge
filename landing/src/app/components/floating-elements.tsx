'use client';

import { motion } from 'framer-motion';
import { ReactNode } from 'react';

interface FloatingElementProps {
  children: ReactNode;
  className?: string;
  delay?: number;
  duration?: number;
  yOffset?: number;
  xOffset?: number;
  rotate?: number;
}

export function FloatingElement({
  children,
  className = '',
  delay = 0,
  duration = 6,
  yOffset = 20,
  xOffset = 10,
  rotate = 5,
}: FloatingElementProps) {
  return (
    <motion.div
      className={className}
      animate={{
        y: [-yOffset, yOffset, -yOffset],
        x: [-xOffset, xOffset, -xOffset],
        rotate: [-rotate, rotate, -rotate],
      }}
      transition={{
        duration,
        repeat: Infinity,
        ease: "easeInOut",
        delay,
      }}
    >
      {children}
    </motion.div>
  );
}

interface GlassCardProps {
  children: ReactNode;
  className?: string;
  glowColor?: string;
}

export function GlassCard({ 
  children, 
  className = '',
  glowColor = 'from-blue-500/20 via-cyan-500/20 to-purple-500/20'
}: GlassCardProps) {
  return (
    <motion.div
      className={`relative group ${className}`}
      whileHover={{ scale: 1.02, y: -5 }}
      transition={{ duration: 0.3 }}
    >
      {/* Glow effect */}
      <div className={`absolute -inset-0.5 bg-gradient-to-r ${glowColor} rounded-2xl blur opacity-0 group-hover:opacity-100 transition duration-500`} />
      
      {/* Glass card */}
      <div className="relative h-full bg-slate-900/80 backdrop-blur-xl border border-slate-700/50 rounded-2xl p-6 overflow-hidden">
        {/* Inner gradient */}
        <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
        
        {/* Shine effect on hover */}
        <motion.div
          className="absolute inset-0 opacity-0 group-hover:opacity-100"
          style={{
            background: 'linear-gradient(105deg, transparent 40%, rgba(255,255,255,0.1) 50%, transparent 60%)',
          }}
          initial={{ x: '-100%' }}
          whileHover={{ x: '100%' }}
          transition={{ duration: 0.6 }}
        />
        
        {children}
      </div>
    </motion.div>
  );
}

// Decorative floating orbs
export function FloatingOrbs() {
  const orbs = [
    { size: 300, color: 'bg-blue-500/30', x: '10%', y: '20%', delay: 0 },
    { size: 200, color: 'bg-cyan-500/20', x: '80%', y: '60%', delay: 2 },
    { size: 250, color: 'bg-purple-500/20', x: '60%', y: '10%', delay: 4 },
    { size: 150, color: 'bg-pink-500/20', x: '30%', y: '70%', delay: 1 },
  ];

  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none">
      {orbs.map((orb, i) => (
        <motion.div
          key={i}
          className={`absolute rounded-full blur-3xl ${orb.color}`}
          style={{
            width: orb.size,
            height: orb.size,
            left: orb.x,
            top: orb.y,
          }}
          animate={{
            scale: [1, 1.2, 1],
            x: [0, 30, 0],
            y: [0, -30, 0],
          }}
          transition={{
            duration: 8,
            repeat: Infinity,
            ease: "easeInOut",
            delay: orb.delay,
          }}
        />
      ))}
    </div>
  );
}

// Floating badges/pills
export function FloatingBadge({ 
  text, 
  icon,
  delay = 0 
}: { 
  text: string; 
  icon?: ReactNode;
  delay?: number;
}) {
  return (
    <FloatingElement delay={delay} yOffset={15} xOffset={5}>
      <div className="flex items-center gap-2 px-4 py-2 bg-slate-800/80 backdrop-blur border border-slate-700 rounded-full text-sm text-slate-300">
        {icon && <span>{icon}</span>}
        <span>{text}</span>
      </div>
    </FloatingElement>
  );
}
