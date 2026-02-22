"use client";

import { useState, useRef, useCallback } from "react";
import { motion } from "framer-motion";
import { Mic, Square, Play, Pause } from "lucide-react";
import { Button } from "@/components/ui/button";

interface AudioRecorderProps {
  onRecordingComplete?: (blob: Blob) => void;
  onRecordingStart?: () => void;
  maxDuration?: number; // in seconds
}

export function AudioRecorder({
  onRecordingComplete,
  onRecordingStart,
  maxDuration = 60,
}: AudioRecorderProps) {
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = () => {
        const blob = new Blob(audioChunksRef.current, { type: "audio/wav" });
        setAudioBlob(blob);
        const url = URL.createObjectURL(blob);
        setAudioUrl(url);
        onRecordingComplete?.(blob);
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start(100); // Collect data every 100ms for streaming
      setIsRecording(true);
      onRecordingStart?.();

      // Start timer
      const startTime = Date.now();
      timerRef.current = setInterval(() => {
        const elapsed = Math.floor((Date.now() - startTime) / 1000);
        setRecordingTime(elapsed);
        
        if (elapsed >= maxDuration) {
          mediaRecorder.stop();
          setIsRecording(false);
          if (timerRef.current) {
            clearInterval(timerRef.current);
            timerRef.current = null;
          }
        }
      }, 1000);

    } catch (error) {
      console.error("Failed to start recording:", error);
    }
  }, [maxDuration, onRecordingComplete, onRecordingStart]);

  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }
  }, [isRecording]);

  const togglePlayback = useCallback(() => {
    if (!audioRef.current || !audioUrl) return;

    if (isPlaying) {
      audioRef.current.pause();
    } else {
      audioRef.current.play();
    }
    setIsPlaying(!isPlaying);
  }, [audioUrl, isPlaying]);

  const clearRecording = useCallback(() => {
    setAudioBlob(null);
    setAudioUrl(null);
    setRecordingTime(0);
    if (audioUrl) {
      URL.revokeObjectURL(audioUrl);
    }
  }, [audioUrl]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  return (
    <div className="glass-panel p-6 space-y-4">
      {/* Recording Controls */}
      <div className="flex items-center justify-center gap-4">
        {!isRecording && !audioBlob && (
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Button
              onClick={startRecording}
              className="w-16 h-16 rounded-full bg-gradient-to-br from-[var(--neon-cyan)] to-[var(--neon-cyan)]/80 hover:from-[var(--neon-cyan)]/90 hover:to-[var(--neon-cyan)]/70 shadow-lg shadow-[var(--neon-cyan)]/25 border-2 border-[var(--neon-cyan)]/50"
            >
              <Mic className="w-6 h-6 text-black" />
            </Button>
          </motion.div>
        )}

        {isRecording && (
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            className="flex items-center gap-4"
          >
            <motion.div
              animate={{ scale: [1, 1.1, 1] }}
              transition={{ duration: 1, repeat: Infinity }}
            >
              <Button
                onClick={stopRecording}
                className="w-16 h-16 rounded-full bg-gradient-to-br from-red-500 to-red-600 hover:from-red-600 hover:to-red-700 shadow-lg shadow-red-500/25 border-2 border-red-400/50"
              >
                <Square className="w-6 h-6 text-white" fill="white" />
              </Button>
            </motion.div>
            
            <div className="text-center">
              <span className="text-2xl font-mono text-red-400">
                {formatTime(recordingTime)}
              </span>
              <p className="text-xs text-[var(--muted-foreground)]">
                / {formatTime(maxDuration)}
              </p>
            </div>
          </motion.div>
        )}

        {audioBlob && !isRecording && (
          <div className="flex items-center gap-4">
            <Button
              onClick={togglePlayback}
              variant="outline"
              className="w-12 h-12 rounded-full neon-border"
            >
              {isPlaying ? (
                <Pause className="w-5 h-5" />
              ) : (
                <Play className="w-5 h-5 ml-0.5" />
              )}
            </Button>

            <audio
              ref={audioRef}
              src={audioUrl || ""}
              onEnded={() => setIsPlaying(false)}
              className="hidden"
            />

            <div className="flex items-center gap-2">
              <span className="text-sm text-[var(--muted-foreground)]">
                {formatTime(recordingTime)}
              </span>
              <Button
                onClick={clearRecording}
                variant="ghost"
                size="sm"
                className="text-red-400 hover:text-red-300"
              >
                Clear
              </Button>
            </div>
          </div>
        )}
      </div>

      {/* Recording Progress Bar */}
      {isRecording && (
        <div className="w-full bg-[var(--muted)] rounded-full h-2 overflow-hidden">
          <motion.div
            className="h-full bg-gradient-to-r from-red-500 to-red-400"
            initial={{ width: 0 }}
            animate={{ width: `${(recordingTime / maxDuration) * 100}%` }}
            transition={{ duration: 1, ease: "linear" }}
          />
        </div>
      )}
    </div>
  );
}
