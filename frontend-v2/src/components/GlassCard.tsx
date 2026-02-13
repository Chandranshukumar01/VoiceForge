import React from 'react';

interface GlassCardProps {
  children: React.ReactNode;
  className?: string;
  hover?: boolean;
}

const GlassCard: React.FC<GlassCardProps> = ({ children, className = '', hover = true }) => {
  return (
    <div className={`
      bg-lumina-glass
      backdrop-blur-md
      border border-lumina-border
      rounded-2xl
      p-6
      shadow-xl
      transition-all
      duration-300
      ${hover ? 'hover:shadow-lumina-accent/20 hover:border-lumina-accent/50 hover:-translate-y-1' : ''}
      ${className}
    `}>
      {children}
    </div>
  );
};

export default GlassCard;
