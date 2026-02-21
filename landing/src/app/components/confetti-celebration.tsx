'use client';

import { useCallback, useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface ConfettiPiece {
  id: number;
  x: number;
  y: number;
  rotation: number;
  color: string;
  scale: number;
}

const colors = ['#60a5fa', '#22d3ee', '#a855f7', '#f472b6', '#34d399', '#fbbf24'];

export function useConfetti() {
  const [confetti, setConfetti] = useState<ConfettiPiece[]>([]);
  const [isActive, setIsActive] = useState(false);

  const fire = useCallback((x?: number, y?: number) => {
    const originX = x ?? window.innerWidth / 2;
    const originY = y ?? window.innerHeight / 2;
    
    const newPieces: ConfettiPiece[] = Array.from({ length: 50 }, (_, i) => ({
      id: Date.now() + i,
      x: originX,
      y: originY,
      rotation: Math.random() * 360,
      color: colors[Math.floor(Math.random() * colors.length)],
      scale: 0.5 + Math.random() * 0.5,
    }));
    
    setConfetti(newPieces);
    setIsActive(true);
    
    setTimeout(() => {
      setConfetti([]);
      setIsActive(false);
    }, 3000);
  }, []);

  return { confetti, isActive, fire };
}

export function ConfettiContainer() {
  const [pieces, setPieces] = useState<ConfettiPiece[]>([]);

  useEffect(() => {
    const handleConfettiEvent = (e: CustomEvent<{ x: number; y: number }>) => {
      const { x, y } = e.detail;
      
      const newPieces: ConfettiPiece[] = Array.from({ length: 30 }, (_, i) => ({
        id: Date.now() + i,
        x,
        y,
        rotation: Math.random() * 360,
        color: colors[Math.floor(Math.random() * colors.length)],
        scale: 0.5 + Math.random() * 0.5,
      }));
      
      setPieces(prev => [...prev, ...newPieces]);
      
      setTimeout(() => {
        setPieces(prev => prev.filter(p => !newPieces.find(np => np.id === p.id)));
      }, 3000);
    };

    window.addEventListener('confetti' as any, handleConfettiEvent);
    return () => window.removeEventListener('confetti' as any, handleConfettiEvent);
  }, []);

  return (
    <div className="fixed inset-0 pointer-events-none z-[9999] overflow-hidden">
      <AnimatePresence>
        {pieces.map((piece) => (
          <motion.div
            key={piece.id}
            className="absolute w-3 h-3 rounded-sm"
            style={{
              backgroundColor: piece.color,
              left: piece.x,
              top: piece.y,
            }}
            initial={{ 
              scale: 0,
              rotate: piece.rotation,
              x: 0,
              y: 0,
            }}
            animate={{ 
              scale: piece.scale,
              rotate: piece.rotation + 720,
              x: (Math.random() - 0.5) * 400,
              y: (Math.random() - 0.5) * 400 - 200,
            }}
            exit={{ 
              scale: 0,
              opacity: 0,
            }}
            transition={{ 
              duration: 2,
              ease: [0.25, 0.46, 0.45, 0.94],
            }}
          />
        ))}
      </AnimatePresence>
    </div>
  );
}

// Fire confetti helper
export function fireConfetti(x?: number, y?: number) {
  const event = new CustomEvent('confetti', { 
    detail: { 
      x: x ?? window.innerWidth / 2, 
      y: y ?? window.innerHeight / 2 
    } 
  });
  window.dispatchEvent(event);
}
