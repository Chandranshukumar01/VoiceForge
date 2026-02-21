'use client';

import { motion } from 'framer-motion';
import { 
  Cpu, 
  Globe, 
  Zap, 
  Database, 
  Cloud, 
  Layers, 
  Code2, 
  Terminal,
  GitBranch,
  Container,
  Server,
  Sparkles
} from 'lucide-react';

const techStack = [
  { name: 'Next.js 16', icon: Globe, color: 'text-white' },
  { name: 'React 19', icon: Code2, color: 'text-cyan-400' },
  { name: 'WebGPU', icon: Cpu, color: 'text-blue-400' },
  { name: 'Three.js', icon: Box, color: 'text-purple-400' },
  { name: 'FastAPI', icon: Zap, color: 'text-green-400' },
  { name: 'PyTorch', icon: Sparkles, color: 'text-orange-400' },
  { name: 'CUDA', icon: Cpu, color: 'text-green-400' },
  { name: 'Docker', icon: Container, color: 'text-blue-500' },
  { name: 'Kubernetes', icon: Server, color: 'text-blue-400' },
  { name: 'Redis', icon: Database, color: 'text-red-500' },
  { name: 'PostgreSQL', icon: Database, color: 'text-blue-400' },
  { name: 'Whisper', icon: Mic, color: 'text-purple-400' },
  { name: 'Git', icon: GitBranch, color: 'text-orange-500' },
  { name: 'TypeScript', icon: Terminal, color: 'text-blue-400' },
  { name: 'Tailwind', icon: Layers, color: 'text-cyan-400' },
  { name: 'Vercel', icon: Cloud, color: 'text-white' },
];

// Simple icon components for items not in lucide
function Box(props: any) {
  return (
    <svg {...props} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
      <polyline points="3.27 6.96 12 12.01 20.73 6.96" />
      <line x1="12" y1="22.08" x2="12" y2="12" />
    </svg>
  );
}

function Mic(props: any) {
  return (
    <svg {...props} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" />
      <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
      <line x1="12" y1="19" x2="12" y2="23" />
      <line x1="8" y1="23" x2="16" y2="23" />
    </svg>
  );
}

interface TechMarqueeProps {
  direction?: 'left' | 'right';
  speed?: number;
  className?: string;
}

export function TechMarquee({ direction = 'left', speed = 30, className = '' }: TechMarqueeProps) {
  const duplicatedTech = [...techStack, ...techStack, ...techStack];
  
  return (
    <div className={`relative overflow-hidden py-8 ${className}`}>
      {/* Gradient fades */}
      <div className="absolute left-0 top-0 bottom-0 w-32 bg-gradient-to-r from-slate-950 to-transparent z-10" />
      <div className="absolute right-0 top-0 bottom-0 w-32 bg-gradient-to-l from-slate-950 to-transparent z-10" />
      
      <motion.div
        className="flex gap-8 items-center"
        animate={{
          x: direction === 'left' ? [0, -50 * techStack.length * 4] : [-50 * techStack.length * 4, 0],
        }}
        transition={{
          x: {
            duration: speed,
            repeat: Infinity,
            ease: "linear",
          },
        }}
      >
        {duplicatedTech.map((tech, i) => (
          <div
            key={`${tech.name}-${i}`}
            className="flex items-center gap-3 px-6 py-3 bg-slate-900/80 backdrop-blur border border-slate-700/50 rounded-full whitespace-nowrap hover:border-slate-600 transition-colors"
          >
            <tech.icon className={`w-5 h-5 ${tech.color}`} />
            <span className="text-slate-300 font-medium">{tech.name}</span>
          </div>
        ))}
      </motion.div>
    </div>
  );
}

export function TechStackSection() {
  return (
    <section className="py-16 bg-slate-950 border-y border-slate-800">
      <div className="text-center mb-8">
        <p className="text-slate-500 text-sm uppercase tracking-wider">Powered by</p>
      </div>
      
      <TechMarquee direction="left" speed={40} />
      <TechMarquee direction="right" speed={50} />
    </section>
  );
}
