'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

interface TypewriterEffectProps {
  text: string;
  className?: string;
  speed?: number;
  delay?: number;
  cursor?: boolean;
  onComplete?: () => void;
}

export function TypewriterEffect({
  text,
  className = '',
  speed = 50,
  delay = 0,
  cursor = true,
  onComplete,
}: TypewriterEffectProps) {
  const [displayText, setDisplayText] = useState('');
  const [showCursor, setShowCursor] = useState(cursor);
  const [isComplete, setIsComplete] = useState(false);

  useEffect(() => {
    let timeout: NodeJS.Timeout;
    
    const startTyping = () => {
      let currentIndex = 0;
      
      const typeNextChar = () => {
        if (currentIndex <= text.length) {
          setDisplayText(text.slice(0, currentIndex));
          currentIndex++;
          
          if (currentIndex <= text.length) {
            timeout = setTimeout(typeNextChar, speed);
          } else {
            setIsComplete(true);
            onComplete?.();
          }
        }
      };
      
      typeNextChar();
    };

    timeout = setTimeout(startTyping, delay);
    
    return () => clearTimeout(timeout);
  }, [text, speed, delay, onComplete]);

  return (
    <span className={`${className} relative`}>
      {displayText}
      {showCursor && !isComplete && (
        <motion.span
          className="inline-block w-[3px] h-[1em] bg-blue-400 ml-1 align-middle"
          animate={{ opacity: [1, 0] }}
          transition={{ duration: 0.5, repeat: Infinity, repeatType: 'reverse' }}
        />
      )}
      {isComplete && cursor && (
        <motion.span
          className="inline-block w-[3px] h-[1em] bg-blue-400 ml-1 align-middle"
          animate={{ opacity: [1, 0] }}
          transition={{ duration: 1, repeat: Infinity, repeatType: 'reverse' }}
        />
      )}
    </span>
  );
}

// Multi-line typewriter with code syntax highlighting
interface CodeTypewriterProps {
  lines: string[];
  className?: string;
  lineDelay?: number;
  charSpeed?: number;
}

export function CodeTypewriter({
  lines,
  className = '',
  lineDelay = 500,
  charSpeed = 30,
}: CodeTypewriterProps) {
  const [currentLine, setCurrentLine] = useState(0);
  const [displayLines, setDisplayLines] = useState<string[]>([]);

  useEffect(() => {
    if (currentLine >= lines.length) return;

    let charIndex = 0;
    const currentText = lines[currentLine];

    const typeChar = () => {
      if (charIndex <= currentText.length) {
        setDisplayLines(prev => {
          const newLines = [...prev];
          newLines[currentLine] = currentText.slice(0, charIndex);
          return newLines;
        });
        charIndex++;

        if (charIndex <= currentText.length) {
          setTimeout(typeChar, charSpeed);
        } else {
          setTimeout(() => setCurrentLine(c => c + 1), lineDelay);
        }
      }
    };

    typeChar();
  }, [currentLine, lines, charSpeed, lineDelay]);

  return (
    <div className={`font-mono text-sm ${className}`}>
      {lines.map((line, i) => (
        <div key={i} className="flex">
          <span className="text-slate-600 w-8 text-right mr-4 select-none">
            {(i + 1).toString().padStart(2, '0')}
          </span>
          <span className={i % 2 === 0 ? 'text-cyan-400' : 'text-purple-400'}>
            {displayLines[i] || ''}
            {i === currentLine && displayLines[i]?.length === lines[i].length && (
              <motion.span
                className="inline-block w-2 h-4 bg-blue-400 ml-1"
                animate={{ opacity: [1, 0] }}
                transition={{ duration: 0.5, repeat: Infinity }}
              />
            )}
          </span>
        </div>
      ))}
    </div>
  );
}
