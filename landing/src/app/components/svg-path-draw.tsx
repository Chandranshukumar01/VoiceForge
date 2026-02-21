'use client';

import { useEffect, useRef } from 'react';
import { motion, useInView, useSpring, useTransform } from 'framer-motion';

interface SVGPathDrawProps {
  path: string;
  className?: string;
  strokeColor?: string;
  strokeWidth?: number;
  duration?: number;
  viewBox?: string;
  width?: string;
  height?: string;
}

export function SVGPathDraw({
  path,
  className = '',
  strokeColor = '#60a5fa',
  strokeWidth = 2,
  duration = 2,
  viewBox = '0 0 100 100',
  width = '100%',
  height = '100%',
}: SVGPathDrawProps) {
  const ref = useRef<SVGSVGElement>(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });
  
  const pathLength = useSpring(0, { duration: duration * 1000 });
  
  useEffect(() => {
    if (isInView) {
      pathLength.set(1);
    }
  }, [isInView, pathLength]);

  const dashArray = useTransform(pathLength, [0, 1], [0, 1000]);
  const dashOffset = useTransform(pathLength, [0, 1], [1000, 0]);

  return (
    <svg
      ref={ref}
      className={className}
      viewBox={viewBox}
      width={width}
      height={height}
      fill="none"
    >
      <motion.path
        d={path}
        stroke={strokeColor}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
        style={{
          strokeDasharray: dashArray,
          strokeDashoffset: dashOffset,
        }}
      />
    </svg>
  );
}

// Neural network path animation
export function NeuralNetworkSVG({ className = '' }: { className?: string }) {
  const ref = useRef<SVGSVGElement>(null);
  const isInView = useInView(ref, { once: true });

  const nodes = [
    { x: 20, y: 20, delay: 0 },
    { x: 20, y: 50, delay: 0.1 },
    { x: 20, y: 80, delay: 0.2 },
    { x: 50, y: 35, delay: 0.3 },
    { x: 50, y: 65, delay: 0.4 },
    { x: 80, y: 20, delay: 0.5 },
    { x: 80, y: 50, delay: 0.6 },
    { x: 80, y: 80, delay: 0.7 },
  ];

  const connections = [
    [0, 3], [0, 4], [1, 3], [1, 4], [2, 3], [2, 4],
    [3, 5], [3, 6], [3, 7], [4, 5], [4, 6], [4, 7],
  ];

  return (
    <svg ref={ref} className={className} viewBox="0 0 100 100" width="100%" height="100%">
      {/* Connections */}
      {connections.map(([from, to], i) => (
        <motion.line
          key={i}
          x1={nodes[from].x}
          y1={nodes[from].y}
          x2={nodes[to].x}
          y2={nodes[to].y}
          stroke="rgba(96, 165, 250, 0.3)"
          strokeWidth="1"
          initial={{ pathLength: 0 }}
          animate={isInView ? { pathLength: 1 } : {}}
          transition={{ duration: 0.5, delay: nodes[from].delay + 0.5 }}
        />
      ))}
      
      {/* Nodes */}
      {nodes.map((node, i) => (
        <motion.circle
          key={i}
          cx={node.x}
          cy={node.y}
          r="4"
          fill="#60a5fa"
          initial={{ scale: 0, opacity: 0 }}
          animate={isInView ? { scale: 1, opacity: 1 } : {}}
          transition={{ 
            duration: 0.3, 
            delay: node.delay,
            type: "spring",
            stiffness: 200
          }}
        />
      ))}
    </svg>
  );
}
