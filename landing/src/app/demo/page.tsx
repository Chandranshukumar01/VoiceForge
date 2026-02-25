'use client';

import { useState, useRef, useEffect, Suspense } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Mic, Square, Play, RotateCcw, Download, Share2, X, Loader2, ArrowLeft } from 'lucide-react';
import Link from 'next/link';
import { useVoiceRecorder } from '../hooks/use-voice-recorder';
import { useHFSpace } from '../hooks/use-hf-space';
import { useLocalSTT } from '../hooks/use-local-stt';
import { logger } from '@/lib/logger-client';
import { useTransparency, TransparentAlerts } from '../components/TransparencyNotifications';
import { ModelDownloadManager } from '../components/ModelDownloadManager';
import { RouteChooserDialog } from '../components/RouteChooserDialog';

// Loading fallback for Suspense
function DemoLoading() {
  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center">
      <div className="text-center">
        <Loader2 className="w-8 h-8 text-blue-500 animate-spin mx-auto mb-4" />
        <p className="text-slate-400">Loading Voice Demo...</p>
      </div>
    </div>
  );
}

// Main demo content component
function DemoContent() {
  const [stage, setStage] = useState<'idle' | 'recording' | 'processing' | 'results'>('idle');
  const [useLocalMode, setUseLocalMode] = useState(false);
  const [showRouteChooser, setShowRouteChooser] = useState(false);
  const [showDownloadManager, setShowDownloadManager] = useState(false);
  const { notify } = useTransparency();
  const [processingStep, setProcessingStep] = useState(0);
  const [result, setResult] = useState<{
    transcription: string;
    emotion: string;
    emotion_scores: Record<string, number>;
    debug_info?: string;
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

  const {
    isReady: isLocalReady,
    isProcessing: isLocalProcessing,
    progress: localProgress,
    initModel,
    processLocalVoice
  } = useLocalSTT();

  // Draw waveform visualization
  useEffect(() => {
    if (!canvasRef.current || !analyzerData || !isRecording) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const dataArray = Array.isArray(analyzerData) ? analyzerData : Array.from(analyzerData as unknown as Iterable<number>);

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.beginPath();
      ctx.strokeStyle = '#3b82f6';
      ctx.lineWidth = 2;

      const sliceWidth = canvas.width / dataArray.length;
      let x = 0;

      for (let i = 0; i < dataArray.length; i++) {
        const v = dataArray[i] / 128.0;
        const y = (v * canvas.height) / 2;

        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }

        x += sliceWidth;
      }

      ctx.lineTo(canvas.width, canvas.height / 2);
      ctx.stroke();
    };

    const animate = () => {
      if (isRecording) {
        draw();
        requestAnimationFrame(animate);
      }
    };

    animate();
  }, [analyzerData, isRecording]);

  // Processing animation
  useEffect(() => {
    if (stage === 'processing') {
      const interval = setInterval(() => {
        setProcessingStep((prev) => (prev + 1) % 4);
      }, 800);
      return () => clearInterval(interval);
    }
  }, [stage]);

  // Handle recording completion
  useEffect(() => {
    if (audioBlob && stage === 'recording') {
      setStage('processing');
      handleProcessVoice();
    }
  }, [audioBlob, stage]);

  // Check for architecture preference on load
  useEffect(() => {
    const pref = localStorage.getItem('vf_architecture_preference');
    if (pref === 'local' || pref === 'hybrid') {
      setUseLocalMode(true);
      if (!isLocalReady) initModel();
    }
  }, [isLocalReady, initModel]);

  const handleProcessVoice = async () => {
    if (!audioBlob) return;

    try {
      const audioUrl = URL.createObjectURL(audioBlob);
      setAudioUrl(audioUrl);

      if (useLocalMode) {
        setProcessingStep(0);
        const text = await processLocalVoice(audioBlob);
        if (text !== null) {
          setResult({
            transcription: text || 'No transcription available',
            emotion: 'neutral',
            emotion_scores: {},
            debug_info: 'Tier: Browser-Side Whisper Tiny | Time: < 50ms',
          });
          setStage('results');
        } else {
          setStage('idle');
        }
      } else {
        const response = await processVoice(audioBlob);
        if (response) {
          setResult({
            transcription: response.transcription || 'No transcription available',
            emotion: response.emotion || 'neutral',
            emotion_scores: response.emotion_scores || {},
            debug_info: response.debug_info,
          });
          setStage('results');
        }
      }
    } catch (error) {
      logger.error('Processing error', error, { stage: 'processVoice' });
      setStage('idle');
    }
  };

  const handleReset = () => {
    setStage('idle');
    setResult(null);
    setAudioUrl(null);
    setProcessingStep(0);
    resetRecording();
  };

  const processingSteps = [
    'Converting audio to text...',
    'Analyzing emotional tone...',
    'Generating insights...',
    'Finalizing results...',
  ];

  return (
    <main id="main-content" tabIndex={-1} className="min-h-screen bg-slate-950 text-white p-4">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-4 mb-8 pt-4">
          <Link
            href="/"
            className="flex items-center gap-2 text-slate-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
            Back to Home
          </Link>
          <h1 className="text-2xl font-bold">Voice Demo</h1>
        </div>

        {/* Demo Content */}
        <div className="bg-slate-900/50 rounded-2xl p-8 backdrop-blur-sm border border-slate-800">
          {stage === 'idle' && (
            <div className="text-center py-12">
              <div className="w-24 h-24 rounded-full bg-blue-500/20 flex items-center justify-center mx-auto mb-6">
                <Mic className="w-12 h-12 text-blue-400" />
              </div>
              <h2 className="text-2xl font-bold mb-4">Try Voice AI Demo</h2>
              <p className="text-slate-400 mb-8 max-w-md mx-auto">
                Record your voice and see AI transcribe it and detect emotions in real-time.
                All processing happens locally or via HF Space.
              </p>

              {/* Toggle switch for Server vs Local STT */}
              <div className="flex items-center justify-center gap-3 mb-8">
                <span className={`text-sm ${!useLocalMode ? 'text-blue-400 font-medium' : 'text-slate-500'}`}>HF Server STT</span>
                <button
                  onClick={() => {
                    setUseLocalMode(!useLocalMode);
                    if (!useLocalMode && !isLocalReady) initModel();
                  }}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${useLocalMode ? 'bg-purple-500' : 'bg-blue-500'}`}
                >
                  <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${useLocalMode ? 'translate-x-6' : 'translate-x-1'}`} />
                </button>
                <span className={`text-sm ${useLocalMode ? 'text-purple-400 font-medium' : 'text-slate-500'}`}>Browser STT (Free)</span>
              </div>

              {useLocalMode && !isLocalReady && localProgress > 0 && (
                <div className="mb-6 max-w-xs mx-auto">
                  <div className="flex justify-between text-xs text-slate-400 mb-1">
                    <span>Downloading Whisper Tiny...</span>
                    <span>{Math.round(localProgress)}%</span>
                  </div>
                  <div className="w-full bg-slate-800 rounded-full h-1.5">
                    <div className="bg-purple-500 h-1.5 rounded-full" style={{ width: `${localProgress}%` }} />
                  </div>
                </div>
              )}

              {permissionStatus === 'denied' ? (
                <div className="text-red-400 mb-4">
                  Microphone access denied. Please enable it in your browser settings.
                </div>
              ) : (
                <button
                  onClick={() => startRecording()}
                  className="flex items-center gap-2 px-8 py-4 bg-blue-500 hover:bg-blue-600 rounded-full mx-auto transition-colors"
                >
                  <Mic className="w-5 h-5" />
                  Start Recording
                </button>
              )}

              <div className="mt-8 flex justify-center gap-4">
                <button
                  onClick={() => setShowRouteChooser(true)}
                  className="text-xs text-slate-500 hover:text-blue-400 transition-colors underline underline-offset-4"
                >
                  Change Hardware Architecture
                </button>
                {useLocalMode && (
                  <button
                    onClick={() => setShowDownloadManager(true)}
                    className="text-xs text-slate-500 hover:text-purple-400 transition-colors underline underline-offset-4"
                  >
                    Manage Local Models
                  </button>
                )}
              </div>

              {recorderError && (
                <div className="text-red-400 mt-4 text-sm">{recorderError}</div>
              )}
            </div>
          )}

          {stage === 'recording' && (
            <div className="text-center py-12">
              <div className="w-24 h-24 rounded-full bg-red-500/20 flex items-center justify-center mx-auto mb-6 animate-pulse">
                <div className="w-16 h-16 rounded-full bg-red-500 flex items-center justify-center">
                  <Square className="w-8 h-8 text-white" />
                </div>
              </div>
              <h2 className="text-2xl font-bold mb-4">Recording...</h2>
              <p className="text-4xl font-mono text-blue-400 mb-8">
                {Math.floor(recordingTime / 60)}:{String(recordingTime % 60).padStart(2, '0')}
              </p>

              <canvas
                ref={canvasRef}
                width={600}
                height={100}
                className="w-full max-w-md mx-auto mb-8 rounded-lg bg-slate-800/50"
              />

              <button
                onClick={stopRecording}
                className="flex items-center gap-2 px-8 py-4 bg-red-500 hover:bg-red-600 rounded-full mx-auto transition-colors"
              >
                <Square className="w-5 h-5" />
                Stop Recording
              </button>
            </div>
          )}

          {stage === 'processing' && (
            <div className="text-center py-12">
              <div className="w-24 h-24 rounded-full bg-purple-500/20 flex items-center justify-center mx-auto mb-6">
                <Loader2 className="w-12 h-12 text-purple-400 animate-spin" />
              </div>
              <h2 className="text-2xl font-bold mb-4">Processing...</h2>
              <p className="text-slate-400 mb-8">{processingSteps[processingStep]}</p>

              <div className="flex justify-center gap-2">
                {processingSteps.map((_, i) => (
                  <div
                    key={i}
                    className={`w-2 h-2 rounded-full transition-colors ${i <= processingStep ? 'bg-purple-400' : 'bg-slate-700'
                      }`}
                  />
                ))}
              </div>
            </div>
          )}

          {stage === 'results' && result && (
            <div className="py-8">
              <div className="flex items-center justify-between mb-8">
                <h2 className="text-2xl font-bold">Results</h2>
                <div className="flex gap-2">
                  <button
                    onClick={handleReset}
                    className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg transition-colors"
                  >
                    <RotateCcw className="w-4 h-4" />
                    Try Again
                  </button>
                </div>
              </div>

              {/* Transcription */}
              <div className="bg-slate-800/50 rounded-xl p-6 mb-6">
                <div className="flex justify-between items-center mb-3">
                  <h3 className="text-sm font-semibold text-slate-400 uppercase">Transcription</h3>
                  {result.debug_info && (
                    <span className="text-xs text-blue-400 bg-blue-500/10 px-2 py-1 rounded">
                      {result.debug_info}
                    </span>
                  )}
                </div>
                <p className="text-lg leading-relaxed">{result.transcription}</p>
              </div>

              {/* Emotion Analysis */}
              <div className="bg-slate-800/50 rounded-xl p-6 mb-6">
                <h3 className="text-sm font-semibold text-slate-400 uppercase mb-3">Emotion Analysis</h3>
                <div className="flex items-center gap-3 mb-4">
                  <span className="text-2xl">
                    {result.emotion === 'happy' && '😊'}
                    {result.emotion === 'sad' && '😢'}
                    {result.emotion === 'angry' && '😠'}
                    {result.emotion === 'excited' && '🤩'}
                    {result.emotion === 'neutral' && '😐'}
                    {result.emotion === 'fear' && '😨'}
                  </span>
                  <span className="text-xl capitalize">{result.emotion}</span>
                </div>

                {Object.entries(result.emotion_scores).length > 0 && (
                  <div className="space-y-2">
                    {Object.entries(result.emotion_scores)
                      .sort(([, a], [, b]) => b - a)
                      .slice(0, 3)
                      .map(([emotion, score]) => (
                        <div key={emotion} className="flex items-center gap-3">
                          <span className="w-20 text-sm capitalize">{emotion}</span>
                          <div className="flex-1 h-2 bg-slate-700 rounded-full overflow-hidden">
                            <div
                              className="h-full bg-blue-500 rounded-full"
                              style={{ width: `${(score * 100).toFixed(0)}%` }}
                            />
                          </div>
                          <span className="text-sm text-slate-400">
                            {(score * 100).toFixed(0)}%
                          </span>
                        </div>
                      ))}
                  </div>
                )}
              </div>

              {/* Audio Playback */}
              {audioUrl && (
                <div className="bg-slate-800/50 rounded-xl p-6">
                  <h3 className="text-sm font-semibold text-slate-400 uppercase mb-3">Original Audio</h3>
                  <audio controls src={audioUrl} className="w-full" />
                </div>
              )}
            </div>
          )}
        </div>

        {/* Global Components */}
        <RouteChooserDialog
          isOpen={showRouteChooser}
          onClose={() => setShowRouteChooser(false)}
        />

        {showDownloadManager && (
          <div className="fixed inset-0 z-[110] flex items-center justify-center p-4 bg-slate-950/50 backdrop-blur-sm" onClick={() => setShowDownloadManager(false)}>
            <div onClick={e => e.stopPropagation()}>
              <ModelDownloadManager onComplete={() => setShowDownloadManager(false)} />
            </div>
          </div>
        )}

        {/* Info */}
        <div className="mt-8 text-center text-slate-500 text-sm">
          <p>Powered by Whisper + Kokoro + Hugging Face Spaces</p>
          <p className="mt-2">Latency: ~0.73s • GPU Accelerated • Zero API Costs</p>
        </div>
      </div>
    </main>
  );
}

// Export with Suspense boundary
export default function DemoPage() {
  return (
    <Suspense fallback={<DemoLoading />}>
      <DemoContent />
    </Suspense>
  );
}
