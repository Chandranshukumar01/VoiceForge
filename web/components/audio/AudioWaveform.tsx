"use client";

import { useEffect, useRef } from "react";
import { motion } from "framer-motion";

interface AudioWaveformProps {
  isRecording: boolean;
  audioData?: Float32Array;
  color?: string;
}

export function AudioWaveform({ 
  isRecording, 
  audioData,
  color = "#00f0ff" 
}: AudioWaveformProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>();

  useEffect(() => {
    if (!isRecording || !canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    // Set canvas size
    const resize = () => {
      canvas.width = canvas.offsetWidth * window.devicePixelRatio;
      canvas.height = canvas.offsetHeight * window.devicePixelRatio;
      ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
    };
    resize();
    window.addEventListener("resize", resize);

    let dataArray: Uint8Array;

    if (audioData) {
      // Use provided audio data
      dataArray = new Uint8Array(audioData.buffer);
    }

    const draw = () => {
      if (!ctx || !canvas) return;

      const width = canvas.offsetWidth;
      const height = canvas.offsetHeight;

      // Clear canvas
      ctx.clearRect(0, 0, width, height);

      // Draw waveform
      ctx.lineWidth = 2;
      ctx.strokeStyle = color;
      ctx.beginPath();

      const barWidth = width / 64;
      const barGap = 2;
      
      for (let i = 0; i < 64; i++) {
        const x = i * (barWidth + barGap);
        
        // Generate height based on audio data or simulate
        let barHeight: number;
        if (dataArray) {
          barHeight = (dataArray[i] / 255) * height * 0.8;
        } else {
          // Simulate waveform when recording
          barHeight = Math.random() * height * 0.6 + height * 0.1;
        }

        // Smooth animation
        const centerY = height / 2;
        
        // Draw rounded bar
        ctx.roundRect(
          x, 
          centerY - barHeight / 2, 
          barWidth - barGap, 
          barHeight,
          4
        );
      }

      ctx.stroke();

      // Add glow effect
      ctx.shadowColor = color;
      ctx.shadowBlur = 20;
      ctx.stroke();
      ctx.shadowBlur = 0;

      if (isRecording) {
        animationRef.current = requestAnimationFrame(draw);
      }
    };

    draw();

    return () => {
      window.removeEventListener("resize", resize);
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isRecording, audioData, color]);

  return (
    <div className="relative w-full h-32 glass-panel overflow-hidden">
      <canvas
        ref={canvasRef}
        className="w-full h-full"
        style={{ width: "100%", height: "100%" }}
      />
      
      {!isRecording && (
        <div className="absolute inset-0 flex flex-col items-center justify-center gap-3">
          {/* Placeholder flat line visualizer */}
          <div className="w-full px-8 flex items-center justify-center gap-1">
            {Array.from({ length: 64 }).map((_, i) => (
              <motion.div
                key={i}
                className="w-1 bg-[var(--neon-cyan)]/20 rounded-full"
                initial={{ height: 2 }}
                animate={{
                  height: [2, 4, 2],
                }}
                transition={{
                  duration: 1.5,
                  repeat: Infinity,
                  delay: i * 0.02,
                  ease: "easeInOut",
                }}
              />
            ))}
          </div>
          <p className="text-[var(--muted-foreground)] text-sm">
            Tap microphone to start recording
          </p>
        </div>
      )}

      {isRecording && (
        <motion.div
          className="absolute top-3 right-3 flex items-center gap-2"
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
        >
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
          </span>
          <span className="text-xs text-red-400 font-medium">Recording</span>
        </motion.div>
      )}
    </div>
  );
}
