'use client';

import { useRef } from 'react';
import { motion, useScroll, useTransform, useSpring } from 'framer-motion';
import { ReactNode } from 'react';

interface ParallaxSectionProps {
  children: ReactNode;
  className?: string;
  speed?: number; // 0.5 = slow, 1 = normal, 2 = fast
  direction?: 'up' | 'down' | 'left' | 'right';
}

export function ParallaxSection({ 
  children, 
  className = '', 
  speed = 0.5,
  direction = 'up' 
}: ParallaxSectionProps) {
  const ref = useRef(null);
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ["start end", "end start"]
  });

  const distance = 100 * speed;
  
  const upTransform = useTransform(scrollYProgress, [0, 1], [distance, -distance]);
  const downTransform = useTransform(scrollYProgress, [0, 1], [-distance, distance]);
  const leftTransform = useTransform(scrollYProgress, [0, 1], [distance, -distance]);
  const rightTransform = useTransform(scrollYProgress, [0, 1], [-distance, distance]);
  const zeroTransform = useTransform(scrollYProgress, [0, 1], [0, 0]);

  const xValue = direction === 'left' ? leftTransform : direction === 'right' ? rightTransform : zeroTransform;
  const yValue = direction === 'up' ? upTransform : direction === 'down' ? downTransform : zeroTransform;

  const springX = useSpring(xValue, { stiffness: 100, damping: 30 });
  const springY = useSpring(yValue, { stiffness: 100, damping: 30 });

  return (
    <div ref={ref} className={`relative overflow-hidden ${className}`}>
      <motion.div style={{ x: springX, y: springY }}>
        {children}
      </motion.div>
    </div>
  );
}

interface ParallaxLayerProps {
  children: ReactNode;
  className?: string;
  depth?: number; // 0 = background, 1 = foreground
}

export function ParallaxLayer({ 
  children, 
  className = '', 
  depth = 0.5 
}: ParallaxLayerProps) {
  const ref = useRef(null);
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ["start end", "end start"]
  });

  const y = useTransform(scrollYProgress, [0, 1], [0, -200 * depth]);
  const opacity = useTransform(scrollYProgress, [0, 0.3, 0.7, 1], [0, 1, 1, 0]);
  const scale = useTransform(scrollYProgress, [0, 0.5, 1], [0.8, 1, 0.8]);

  return (
    <motion.div
      ref={ref}
      style={{ y, opacity, scale }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

// Multi-layer parallax container
interface MultiLayerParallaxProps {
  layers: Array<{
    children: ReactNode;
    depth: number;
    className?: string;
  }>;
  className?: string;
}

export function MultiLayerParallax({ layers, className = '' }: MultiLayerParallaxProps) {
  return (
    <div className={`relative ${className}`}>
      {layers.map((layer, index) => (
        <ParallaxLayer
          key={index}
          depth={layer.depth}
          className={`${layer.className || ''} ${index > 0 ? 'absolute inset-0' : ''}`}
        >
          {layer.children}
        </ParallaxLayer>
      ))}
    </div>
  );
}
