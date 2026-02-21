'use client';

import { useRef, useEffect, useState, ReactNode } from 'react';
import { motion, useScroll, useSpring, useTransform, useVelocity } from 'framer-motion';

interface VelocitySkewProps {
  children: ReactNode;
  className?: string;
  maxSkew?: number;
}

export function VelocitySkew({ children, className = '', maxSkew = 10 }: VelocitySkewProps) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollY } = useScroll();
  const scrollVelocity = useVelocity(scrollY);
  const smoothVelocity = useSpring(scrollVelocity, { damping: 50, stiffness: 400 });
  const skewX = useTransform(smoothVelocity, [-1000, 1000], [maxSkew, -maxSkew]);
  const skewY = useTransform(smoothVelocity, [-1000, 1000], [-2, 2]);

  return (
    <motion.div
      ref={ref}
      className={className}
      style={{
        skewX,
        skewY,
      }}
    >
      {children}
    </motion.div>
  );
}

// Hook to detect scroll velocity
export function useScrollVelocity() {
  const [velocity, setVelocity] = useState(0);
  const lastScrollY = useRef(0);
  const lastTime = useRef(Date.now());

  useEffect(() => {
    const handleScroll = () => {
      const currentTime = Date.now();
      const currentScrollY = window.scrollY;
      const timeDelta = currentTime - lastTime.current;
      
      if (timeDelta > 0) {
        const velocity = (currentScrollY - lastScrollY.current) / timeDelta;
        setVelocity(velocity);
      }
      
      lastScrollY.current = currentScrollY;
      lastTime.current = currentTime;
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return velocity;
}

// Velocity-based text scramble
export function VelocityText({ text, className = '' }: { text: string; className?: string }) {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  const [displayText, setDisplayText] = useState(text);
  const velocity = useScrollVelocity();
  const [isScrolling, setIsScrolling] = useState(false);

  useEffect(() => {
    const scrollTimeout = setTimeout(() => {
      setIsScrolling(false);
      setDisplayText(text);
    }, 150);

    if (Math.abs(velocity) > 0.5) {
      setIsScrolling(true);
      const scrambled = text
        .split('')
        .map((char, i) => {
          if (char === ' ') return ' ';
          const randomIndex = Math.floor(Math.random() * chars.length);
          return Math.random() > 0.7 ? chars[randomIndex] : char;
        })
        .join('');
      setDisplayText(scrambled);
    }

    return () => clearTimeout(scrollTimeout);
  }, [velocity, text]);

  return (
    <span className={`font-mono ${className}`}>
      {displayText}
    </span>
  );
}
