'use client';

import { motion } from 'framer-motion';
import { useInView } from 'framer-motion';
import { useRef } from 'react';

interface AnimatedHeaderProps {
  children: string;
  className?: string;
  as?: 'h1' | 'h2' | 'h3';
}

export function AnimatedHeader({ children, className = '', as: Tag = 'h2' }: AnimatedHeaderProps) {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });
  
  const letters = children.split('');
  
  const container = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.03,
        delayChildren: 0.1,
      },
    },
  };

  const child = {
    hidden: {
      opacity: 0,
      y: 50,
      rotateX: -90,
    },
    visible: {
      opacity: 1,
      y: 0,
      rotateX: 0,
      transition: {
        type: "spring" as const,
        damping: 12,
        stiffness: 100,
      },
    },
  };

  return (
    <motion.div
      ref={ref}
      variants={container}
      initial="hidden"
      animate={isInView ? "visible" : "hidden"}
      className={`relative ${className}`}
      style={{ perspective: 1000 }}
    >
      <Tag className="relative inline-block">
        {/* Gradient stroke effect */}
        <span 
          className="absolute -inset-1 blur-lg opacity-50 bg-gradient-to-r from-blue-500 via-cyan-400 to-purple-500"
          aria-hidden="true"
        />
        
        {/* Main text with letter animation */}
        <span className="relative flex overflow-hidden">
          {letters.map((letter, index) => (
            <motion.span
              key={index}
              variants={child}
              className={`inline-block ${letter === ' ' ? 'w-[0.3em]' : ''}`}
              style={{ 
                background: 'linear-gradient(135deg, #60a5fa 0%, #22d3ee 50%, #a855f7 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
                backgroundClip: 'text',
              }}
            >
              {letter === ' ' ? '\u00A0' : letter}
            </motion.span>
          ))}
        </span>
        
        {/* Underline animation */}
        <motion.div
          className="absolute -bottom-2 left-0 h-1 bg-gradient-to-r from-blue-500 via-cyan-400 to-purple-500 rounded-full"
          initial={{ width: 0 }}
          animate={isInView ? { width: "100%" } : { width: 0 }}
          transition={{ duration: 0.8, delay: 0.5, ease: "easeOut" }}
        />
      </Tag>
    </motion.div>
  );
}

export function SectionHeader({ 
  title, 
  subtitle, 
  align = 'center' 
}: { 
  title: string; 
  subtitle?: string; 
  align?: 'left' | 'center' | 'right';
}) {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });
  
  const alignClasses = {
    left: 'text-left',
    center: 'text-center',
    right: 'text-right',
  };

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 30 }}
      animate={isInView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6 }}
      className={`mb-16 ${alignClasses[align]}`}
    >
      <AnimatedHeader 
        as="h2" 
        className="text-4xl md:text-5xl lg:text-6xl font-bold mb-4"
      >
        {title}
      </AnimatedHeader>
      
      {subtitle && (
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={isInView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="text-slate-400 text-lg md:text-xl max-w-2xl mx-auto"
        >
          {subtitle}
        </motion.p>
      )}
    </motion.div>
  );
}
