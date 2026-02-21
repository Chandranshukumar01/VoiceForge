'use client';

import { motion } from 'framer-motion';
import { ReactNode } from 'react';

interface GradientButtonProps {
  children: ReactNode;
  onClick?: () => void;
  href?: string;
  size?: 'sm' | 'md' | 'lg';
  variant?: 'primary' | 'secondary' | 'outline';
  className?: string;
  icon?: ReactNode;
}

export function GradientButton({
  children,
  onClick,
  href,
  size = 'md',
  variant = 'primary',
  className = '',
  icon,
}: GradientButtonProps) {
  const sizeClasses = {
    sm: 'px-4 py-2 text-sm',
    md: 'px-6 py-3 text-base',
    lg: 'px-8 py-4 text-lg',
  };

  const variants = {
    primary: 'from-blue-600 via-cyan-500 to-blue-600',
    secondary: 'from-purple-600 via-pink-500 to-purple-600',
    outline: 'from-slate-700 via-slate-600 to-slate-700',
  };

  const ButtonContent = () => (
    <>
      {/* Background gradient */}
      <motion.div
        className={`absolute inset-0 bg-gradient-to-r ${variants[variant]} opacity-100`}
        whileHover={{ scale: 1.05 }}
        transition={{ duration: 0.3 }}
      />
      
      {/* Shine effect */}
      <motion.div
        className="absolute inset-0 opacity-0"
        style={{
          background: 'linear-gradient(105deg, transparent 40%, rgba(255,255,255,0.3) 45%, rgba(255,255,255,0.5) 50%, rgba(255,255,255,0.3) 55%, transparent 60%)',
        }}
        whileHover={{
          opacity: 1,
          x: ['100%', '-100%'],
        }}
        transition={{
          x: {
            repeat: Infinity,
            duration: 1.5,
            ease: 'linear',
          },
          opacity: {
            duration: 0.2,
          },
        }}
      />
      
      {/* Glow effect */}
      <div className="absolute -inset-1 bg-gradient-to-r from-blue-500 via-cyan-500 to-purple-500 rounded-lg blur opacity-0 group-hover:opacity-30 transition-opacity duration-500" />
      
      {/* Content */}
      <span className="relative flex items-center gap-2 font-semibold text-white">
        {icon && <span className="flex-shrink-0">{icon}</span>}
        {children}
      </span>
    </>
  );

  const baseClasses = `
    relative group overflow-hidden rounded-lg
    ${sizeClasses[size]}
    ${variant === 'outline' ? 'border border-slate-600' : ''}
    transition-all duration-300
    hover:scale-105 hover:shadow-2xl
    active:scale-95
    disabled:opacity-50 disabled:cursor-not-allowed
    ${className}
  `;

  if (href) {
    return (
      <motion.a
        href={href}
        className={baseClasses}
        whileHover={{ y: -2 }}
        whileTap={{ scale: 0.95 }}
      >
        <ButtonContent />
      </motion.a>
    );
  }

  return (
    <motion.button
      onClick={onClick}
      className={baseClasses}
      whileHover={{ y: -2 }}
      whileTap={{ scale: 0.95 }}
    >
      <ButtonContent />
    </motion.button>
  );
}

// Magnetic button effect
export function MagneticButton({
  children,
  className = '',
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <motion.div
      className={`relative inline-block ${className}`}
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
    >
      <motion.div
        className="absolute -inset-2 bg-gradient-to-r from-blue-500 via-cyan-500 to-purple-500 rounded-xl opacity-20 blur-lg"
        animate={{
          scale: [1, 1.2, 1],
          opacity: [0.2, 0.4, 0.2],
        }}
        transition={{
          duration: 3,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
      />
      <div className="relative bg-slate-900 border border-slate-700 rounded-xl px-6 py-4 text-white font-semibold">
        {children}
      </div>
    </motion.div>
  );
}
