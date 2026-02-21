'use client';

import { motion } from 'framer-motion';

interface SoundWaveProps {
  className?: string;
  barCount?: number;
  color?: string;
  isPlaying?: boolean;
}

export function SoundWave({ 
  className = '', 
  barCount = 20,
  color = '#60a5fa',
  isPlaying = true
}: SoundWaveProps) {
  return (
    <div className={`flex items-center justify-center gap-1 ${className}`}>
      {Array.from({ length: barCount }).map((_, i) => (
        <motion.div
          key={i}
          className="w-1 rounded-full"
          style={{ backgroundColor: color }}
          animate={{
            height: isPlaying ? [8, 24 + Math.random() * 20, 8] : 8,
            opacity: isPlaying ? 1 : 0.5,
          }}
          transition={{
            duration: 0.5 + Math.random() * 0.5,
            repeat: Infinity,
            repeatType: "reverse",
            delay: i * 0.05,
            ease: "easeInOut",
          }}
        />
      ))}
    </div>
  );
}

// Circular sound wave
export function CircularSoundWave({ 
  className = '',
  size = 200,
  color = '#60a5fa'
}: { 
  className?: string;
  size?: number;
  color?: string;
}) {
  const bars = 60;
  
  return (
    <div 
      className={`relative ${className}`}
      style={{ width: size, height: size }}
    >
      {Array.from({ length: bars }).map((_, i) => {
        const angle = (i / bars) * 360;
        return (
          <motion.div
            key={i}
            className="absolute left-1/2 top-1/2 w-1 origin-bottom rounded-full"
            style={{
              height: size / 3,
              backgroundColor: color,
              transform: `rotate(${angle}deg) translateY(-${size / 4}px)`,
            }}
            animate={{
              scaleY: [0.3, 1, 0.3],
              opacity: [0.5, 1, 0.5],
            }}
            transition={{
              duration: 1,
              repeat: Infinity,
              delay: i * 0.02,
              ease: "easeInOut",
            }}
          />
        );
      })}
    </div>
  );
}

// Audio visualizer bars
export function AudioVisualizer({ 
  className = '',
  bars = 32 
}: { 
  className?: string;
  bars?: number;
}) {
  return (
    <div className={`flex items-end justify-center gap-[2px] h-16 ${className}`}>
      {Array.from({ length: bars }).map((_, i) => (
        <motion.div
          key={i}
          className="w-2 bg-gradient-to-t from-blue-500 to-cyan-400 rounded-t-sm"
          animate={{
            height: [`${20 + Math.random() * 30}%`, `${60 + Math.random() * 40}%`, `${20 + Math.random() * 30}%`],
          }}
          transition={{
            duration: 0.4 + Math.random() * 0.4,
            repeat: Infinity,
            repeatType: "reverse",
            ease: "easeInOut",
          }}
        />
      ))}
    </div>
  );
}
