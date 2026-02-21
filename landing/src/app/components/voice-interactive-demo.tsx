'use client';

import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Mic, Square, Play, RotateCcw, Download, Share2, X, Loader2 } from 'lucide-react';
import { useVoiceRecorder } from '../hooks/use-voice-recorder';
import { useHFSpace } from '../hooks/use-hf-space';

interface VoiceInteractiveDemoProps {
  isOpen: boolean;
  onClose: () => void;
}

export function VoiceInteractiveDemo({ isOpen, onClose }: VoiceInteractiveDemoProps) {
  const [stage, setStage] = useState<'idle' | 'recording' | 'processing' | 'results'>('idle');
  const [processingStep, setProcessingStep] = useState(0);
  const [result, setResult] = useState<{
    transcription: string;
    emotion: string;
    emotion_scores: Record<string, number>;
  } | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const { 
    isRecording, 
    recordingTime, 
    audioBlob, 
    analyzerData, 
    error: recorderError,
    permissionStatus,
    startRecording, 
    stopRecording, 
    resetRecording 
  } = useVoiceRecorder();

  const {
    status: hfStatus,
    isProcessing: isHFProcessing,
    error: hfError,
    processVoice,
  } = useHFSpace();

  // Draw waveform visualization
  useEffect(() => {
    if (!canvasRef.current || !analyzerData || !isRecording) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const { frequencyData, averageVolume } = analyzerData;
    const width = canvas.width;
    const height = canvas.height;

    // Clear canvas
    ctx.clearRect(0, 0, width, height);

    // Draw gradient background
    const gradient = ctx.createLinearGradient(0, 0, width, 0);
    gradient.addColorStop(0, 'rgba(59, 130, 246, 0.1)');
    gradient.addColorStop(0.5, 'rgba(59, 130, 246, 0.3)');
    gradient.addColorStop(1, 'rgba(59, 130, 246, 0.1)');
    
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, width, height);

    // Draw waveform
    ctx.beginPath();
    ctx.strokeStyle = `rgba(59, 130, 246, ${0.5 + averageVolume * 0.5})`;
    ctx.lineWidth = 2;

    const barWidth = width / frequencyData.length;
    
    for (let i = 0; i < frequencyData.length; i++) {
      const barHeight = (frequencyData[i] / 255) * height * 0.8;
      const x = i * barWidth;
      const y = (height - barHeight) / 2;
      
      if (i === 0) {
        ctx.moveTo(x, y + barHeight / 2);
      } else {
        ctx.lineTo(x, y + barHeight / 2);
      }
    }
    
    ctx.stroke();

    // Draw center line
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(59, 130, 246, 0.3)';
    ctx.lineWidth = 1;
    ctx.moveTo(0, height / 2);
    ctx.lineTo(width, height / 2);
    ctx.stroke();
  }, [analyzerData, isRecording]);

  // Handle recording complete
  useEffect(() => {
    if (audioBlob && stage === 'recording') {
      handleProcessing();
    }
  }, [audioBlob, stage]);

  const handleStartRecording = async () => {
    resetRecording();
    setStage('recording');
    setResult(null);
    await startRecording(5000); // 5 seconds max
  };

  const handleStopRecording = () => {
    stopRecording();
  };

  const handleProcessing = async () => {
    if (!audioBlob) return;

    setStage('processing');
    
    const processingSteps = ['uploading', 'transcribing', 'analyzing', 'generating_tts'];
    
    const result = await processVoice(audioBlob, (step) => {
      const stepIndex = processingSteps.indexOf(step);
      if (stepIndex >= 0) {
        setProcessingStep(stepIndex);
      }
    });

    if (result) {
      setResult(result);
      if (result.tts_url) {
        setAudioUrl(result.tts_url);
      }
      setStage('results');
    } else {
      setStage('idle');
    }
  };

  const handleReset = () => {
    resetRecording();
    setStage('idle');
    setResult(null);
    setAudioUrl(null);
    setProcessingStep(0);
  };

  const formatTime = (ms: number) => {
    const seconds = Math.floor(ms / 1000);
    const remainingMs = Math.floor((ms % 1000) / 10);
    return `${seconds}.${remainingMs.toString().padStart(2, '0')}s`;
  };

  const emotionColors: Record<string, string> = {
    joy: '#fbbf24',
    sadness: '#60a5fa',
    anger: '#f87171',
    fear: '#a78bfa',
    surprise: '#fbbf24',
    neutral: '#9ca3af',
    disgust: '#a3e635',
  };

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4"
        onClick={(e) => e.target === e.currentTarget && onClose()}
      >
        <motion.div
          initial={{ scale: 0.9, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          exit={{ scale: 0.9, opacity: 0 }}
          className="bg-slate-900 border border-slate-700 rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto shadow-2xl"
        >
          {/* Header */}
          <div className="flex items-center justify-between p-6 border-b border-slate-800">
            <div>
              <h2 className="text-xl font-semibold text-white">Talk to My AI</h2>
              <p className="text-sm text-slate-400">Happens in 0.73s using WebGPU in your browser</p>
            </div>
            <button
              onClick={onClose}
              className="p-2 hover:bg-slate-800 rounded-lg transition-colors"
            >
              <X className="w-5 h-5 text-slate-400" />
            </button>
          </div>

          {/* Content */}
          <div className="p-6">
            {/* Stage: Idle */}
            {stage === 'idle' && (
              <div className="text-center py-12">
                <div className="w-24 h-24 mx-auto mb-6 bg-blue-500/20 rounded-full flex items-center justify-center">
                  <Mic className="w-12 h-12 text-blue-400" />
                </div>
                <h3 className="text-xl font-semibold text-white mb-2">Ready to Record</h3>
                <p className="text-slate-400 mb-6">
                  Click the button below and speak for up to 5 seconds. Your voice will be processed by our AI.
                </p>
                {permissionStatus === 'denied' && (
                  <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 mb-4">
                    <p className="text-red-400 text-sm">
                      Microphone access denied. Please enable it in your browser settings.
                    </p>
                  </div>
                )}
                <button
                  onClick={handleStartRecording}
                  disabled={permissionStatus === 'denied' || !hfStatus.online}
                  className="px-8 py-4 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 text-white rounded-xl font-semibold transition-all flex items-center gap-2 mx-auto"
                >
                  <Mic className="w-5 h-5" />
                  Start Recording
                </button>
              </div>
            )}

            {/* Stage: Recording */}
            {stage === 'recording' && (
              <div className="text-center py-8">
                <div className="relative mb-6">
                  {/* Waveform canvas */}
                  <canvas
                    ref={canvasRef}
                    width={400}
                    height={120}
                    className="w-full h-32 bg-slate-950 rounded-xl border border-slate-800"
                  />
                  
                  {/* Recording indicator */}
                  <div className="absolute top-4 right-4 flex items-center gap-2">
                    <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse" />
                    <span className="text-red-400 text-sm font-mono">
                      {formatTime(recordingTime)}
                    </span>
                  </div>
                </div>

                <p className="text-slate-400 mb-6">Recording... Speak clearly</p>

                <button
                  onClick={handleStopRecording}
                  className="px-8 py-4 bg-red-600 hover:bg-red-500 text-white rounded-xl font-semibold transition-all flex items-center gap-2 mx-auto"
                >
                  <Square className="w-5 h-5 fill-current" />
                  Stop Recording
                </button>
              </div>
            )}

            {/* Stage: Processing */}
            {stage === 'processing' && (
              <div className="text-center py-12">
                <Loader2 className="w-12 h-12 text-blue-400 animate-spin mx-auto mb-6" />
                <h3 className="text-xl font-semibold text-white mb-4">Processing...</h3>
                
                <div className="space-y-3 max-w-xs mx-auto">
                  {[
                    { label: 'Uploading audio', step: 0 },
                    { label: 'Transcribing speech', step: 1 },
                    { label: 'Analyzing emotion', step: 2 },
                    { label: 'Generating response', step: 3 },
                  ].map(({ label, step }) => (
                    <div key={step} className="flex items-center gap-3">
                      <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs ${
                        processingStep > step ? 'bg-green-500 text-white' :
                        processingStep === step ? 'bg-blue-500 text-white animate-pulse' :
                        'bg-slate-700 text-slate-500'
                      }`}>
                        {processingStep > step ? '✓' : step + 1}
                      </div>
                      <span className={`text-sm ${
                        processingStep >= step ? 'text-white' : 'text-slate-500'
                      }`}>
                        {label}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Stage: Results */}
            {stage === 'results' && result && (
              <div className="space-y-6">
                {/* Transcription */}
                <div className="bg-slate-950 rounded-xl p-4 border border-slate-800">
                  <h4 className="text-sm font-medium text-slate-400 mb-2">Transcription</h4>
                  <p className="text-white text-lg">{result.transcription}</p>
                </div>

                {/* Emotion Analysis */}
                <div className="bg-slate-950 rounded-xl p-4 border border-slate-800">
                  <h4 className="text-sm font-medium text-slate-400 mb-3">Emotion Analysis</h4>
                  <div className="space-y-3">
                    {Object.entries(result.emotion_scores)
                      .sort(([,a], [,b]) => b - a)
                      .slice(0, 5)
                      .map(([emotion, score]) => (
                        <div key={emotion} className="flex items-center gap-3">
                          <span className="text-sm text-slate-300 capitalize w-20">{emotion}</span>
                          <div className="flex-1 h-2 bg-slate-800 rounded-full overflow-hidden">
                            <motion.div
                              initial={{ width: 0 }}
                              animate={{ width: `${score * 100}%` }}
                              transition={{ duration: 0.5, delay: 0.1 }}
                              className="h-full rounded-full"
                              style={{ backgroundColor: emotionColors[emotion] || '#60a5fa' }}
                            />
                          </div>
                          <span className="text-sm text-slate-400 w-12 text-right">
                            {Math.round(score * 100)}%
                          </span>
                        </div>
                      ))}
                  </div>
                </div>

                {/* TTS Audio */}
                {audioUrl && (
                  <div className="bg-slate-950 rounded-xl p-4 border border-slate-800">
                    <h4 className="text-sm font-medium text-slate-400 mb-3">AI Response</h4>
                    <audio controls className="w-full">
                      <source src={audioUrl} type="audio/wav" />
                    </audio>
                  </div>
                )}

                {/* Actions */}
                <div className="flex gap-3 pt-4">
                  <button
                    onClick={handleReset}
                    className="flex-1 px-4 py-3 bg-blue-600 hover:bg-blue-500 text-white rounded-lg font-medium transition-colors flex items-center justify-center gap-2"
                  >
                    <RotateCcw className="w-4 h-4" />
                    Try Again
                  </button>
                  {audioBlob && (
                    <a
                      href={URL.createObjectURL(audioBlob)}
                      download="voiceforge-recording.webm"
                      className="px-4 py-3 bg-slate-700 hover:bg-slate-600 text-white rounded-lg font-medium transition-colors flex items-center gap-2"
                    >
                      <Download className="w-4 h-4" />
                      Download
                    </a>
                  )}
                </div>
              </div>
            )}

            {/* Error Display */}
            {(recorderError || hfError) && (
              <div className="mt-4 bg-red-500/10 border border-red-500/30 rounded-lg p-4">
                <p className="text-red-400 text-sm">
                  Error: {recorderError || hfError}
                </p>
                <button
                  onClick={handleReset}
                  className="mt-2 text-red-400 hover:text-red-300 text-sm underline"
                >
                  Try again
                </button>
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="px-6 py-4 border-t border-slate-800 bg-slate-950/50 rounded-b-2xl">
            <p className="text-xs text-slate-500 text-center">
              Powered by Hugging Face Space • {hfStatus.online ? 'Connected' : 'Disconnected'} • 
              Latency: {hfStatus.latency}ms
            </p>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}
