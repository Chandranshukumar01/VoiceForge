"use client";

import { useState, useCallback, useEffect } from "react";
import { motion } from "framer-motion";
import dynamic from "next/dynamic";
import { Mic, Keyboard, Settings, Activity, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { AudioWaveform } from "@/components/audio/AudioWaveform";
import { AudioRecorder } from "@/components/audio/AudioRecorder";
import { ErrorBanner } from "@/components/ui/error-banner";
import { websocketSingleton, type VoiceForgeMessage } from "@/lib/websocket-singleton";
import { useAdaptiveVoiceForge } from "@/hooks/useAdaptiveVoiceForge";

// Lazy-load RealHardwareMetrics for faster TTI (Section 9.5)
const RealHardwareMetrics = dynamic(
  () => import("@/components/RealHardwareMetrics").then((m) => ({ default: m.RealHardwareMetrics })),
  { loading: () => <div className="glass-panel p-4 h-32 animate-pulse rounded-lg" /> }
);

// Pipeline visualization component with animated pulse
function PipelineVisualizer({ activeStep }: { activeStep: string }) {
  const steps = [
    { id: "vad", label: "VAD", icon: "🎤", desc: "Voice Activity" },
    { id: "stt", label: "STT", icon: "📝", desc: "Speech-to-Text" },
    { id: "llm", label: "LLM", icon: "🧠", desc: "Processing" },
    { id: "tts", label: "TTS", icon: "🔊", desc: "Text-to-Speech" },
  ];

  const activeIndex = steps.findIndex(s => s.id === activeStep);

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between">
        {steps.map((step, index) => (
          <div key={step.id} className="flex items-center flex-1">
            <motion.div
              className={`flex flex-col items-center p-3 rounded-xl transition-all duration-300 relative ${
                activeStep === step.id
                  ? "bg-[var(--neon-cyan)]/20 border-2 border-[var(--neon-cyan)]/50"
                  : "bg-[var(--muted)]/30 border border-transparent"
              }`}
              animate={
                activeStep === step.id
                  ? { 
                      scale: 1.05, 
                      boxShadow: "0 0 20px rgba(0, 240, 255, 0.4)",
                    }
                  : { scale: 1 }
              }
            >
              <span className="text-2xl mb-1">{step.icon}</span>
              <span className={`text-xs font-medium ${
                activeStep === step.id ? "text-[var(--neon-cyan)]" : "text-[var(--foreground)]"
              }`}>
                {step.label}
              </span>
              <span className="text-[10px] text-[var(--muted-foreground)]">
                {step.desc}
              </span>
              {activeStep === step.id && (
                <motion.div
                  className="absolute inset-0 rounded-xl border-2 border-[var(--neon-cyan)]"
                  animate={{
                    opacity: [0.5, 1, 0.5],
                  }}
                  transition={{
                    duration: 1.5,
                    repeat: Infinity,
                    ease: "easeInOut",
                  }}
                />
              )}
            </motion.div>
            
            {index < steps.length - 1 && (
              <div className="relative flex-1 mx-2 h-px bg-[var(--muted)]/50 overflow-hidden">
                {/* Animated pulse line */}
                {activeIndex >= 0 && index < activeIndex && (
                  <motion.div
                    className="absolute inset-0 bg-gradient-to-r from-[var(--neon-cyan)]/50 to-[var(--neon-cyan)]"
                    initial={{ width: 0 }}
                    animate={{ width: "100%" }}
                    transition={{ duration: 0.3 }}
                  />
                )}
                {activeIndex === index && (
                  <motion.div
                    className="absolute inset-0 bg-gradient-to-r from-transparent via-[var(--neon-cyan)] to-transparent"
                    initial={{ x: "-100%" }}
                    animate={{ x: "200%" }}
                    transition={{
                      duration: 1.5,
                      repeat: Infinity,
                      ease: "linear",
                    }}
                    style={{ width: "50%" }}
                  />
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

// Simple latency display component
function LatencyDisplay({ latency, status }: { latency: number; status: string }) {
  const isConnected = status === "connected";
  
  return (
    <div className="glass-panel p-4 space-y-3">
      <div className="flex items-center gap-2">
        <Activity className={`w-4 h-4 ${isConnected ? "text-[var(--neon-green)]" : "text-yellow-500"}`} />
        <span className="text-base font-semibold text-[var(--foreground)]">Connection</span>
      </div>
      
      <div className="space-y-2">
        <div className="flex justify-between text-xs">
          <span className="text-[var(--muted-foreground)]">WebSocket Latency</span>
          <span className={`font-mono ${latency < 100 ? "text-[var(--neon-green)]" : latency < 300 ? "text-yellow-400" : "text-red-400"}`}>
            {isConnected ? `${latency}ms` : "--"}
          </span>
        </div>
        <div className="h-1.5 bg-[var(--muted)] rounded-full overflow-hidden">
          <motion.div
            className={`h-full ${latency < 100 ? "bg-[var(--neon-green)]" : latency < 300 ? "bg-yellow-400" : "bg-red-400"}`}
            initial={{ width: 0 }}
            animate={{ width: isConnected ? `${Math.min((latency / 500) * 100, 100)}%` : 0 }}
            transition={{ duration: 0.5 }}
          />
        </div>
        <div className="flex justify-between text-xs">
          <span className="text-[var(--muted-foreground)]">Status</span>
          <span className={`font-medium ${isConnected ? "text-[var(--neon-green)]" : status === "disconnected" ? "text-red-400" : "text-yellow-400"}`}>
            {isConnected ? "Connected" : status === "disconnected" ? "Disconnected" : "Connecting..."}
          </span>
        </div>
      </div>
    </div>
  );
}

// Main Voice Interface
export default function VoiceForgePro() {
  const [activeMode, setActiveMode] = useState<"voice" | "text">("voice");
  const [isRecording, setIsRecording] = useState(false);
  const [activeStep, setActiveStep] = useState("vad");
  const [messages, setMessages] = useState<Array<{ role: "user" | "assistant"; content: string }>>([]);
  const [status, setStatus] = useState<string>("disconnected");
  const [latency, setLatency] = useState(0);
  const [recordedBlob, setRecordedBlob] = useState<Blob | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [processingStatus, setProcessingStatus] = useState("");
  const [textInput, setTextInput] = useState("");
  const [error, setError] = useState<string | Error | null>(null);
  const [activeModels, setActiveModels] = useState<{
    stt?: { name: string; status: string; enabled?: boolean };
    llm?: { name: string; status: string };
    tts?: { name: string; status: string; enabled?: boolean };
  } | null>(null);

  const { profile, currentQuality, isLowEndDevice } = useAdaptiveVoiceForge();
  
  // Fetch active models from backend
  useEffect(() => {
    const fetchModels = async () => {
      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
        const response = await fetch(`${apiUrl}/api/v1/health/models`);
        if (response.ok) {
          const data = await response.json();
          setActiveModels(data);
        } else {
          console.error('Failed to fetch models:', response.status);
        }
      } catch (err) {
        console.error('Failed to fetch models:', err);
      }
    };
    fetchModels();
  }, []);
  
  // Use WebSocket singleton - survives React StrictMode double-mount
  useEffect(() => {
    // Subscribe to status changes
    const unsubscribeStatus = websocketSingleton.onStatusChange((newStatus) => {
      setStatus(newStatus);
    });
    
    // Subscribe to messages
    const unsubscribeMessage = websocketSingleton.onMessage((msg) => {
      console.log("[VoiceForge] Received:", msg.type);
      
      // Calculate latency from pong
      if (msg.type === "pong" && msg.timestamp) {
        const roundTrip = Date.now() - msg.timestamp;
        setLatency(roundTrip);
      }
      
      // Handle progress updates
      if (msg.type === "progress") {
        const progressMsg = msg as unknown as { stage: string; progress: number; message?: string; status?: string };
        setProcessingStatus(progressMsg.message || `${progressMsg.stage}: ${progressMsg.progress}%`);
        
        // If complete, clear processing state
        if (progressMsg.status === "complete" && progressMsg.stage === "transcription") {
          setIsProcessing(false);
        }
        return;
      }
      
      if (msg.type === "transcription") {
        setActiveStep("llm");
        setIsProcessing(false);
        setProcessingStatus(`Done! Processed in ${msg.processing_time || '?'}s (RTF: ${msg.rtf || '?'}x)`);
        setMessages((prev) => [...prev, { role: "user", content: msg.text || "" }]);
        setError(null); // Clear any previous errors
      } else if (msg.type === "audio_chunk") {
        setActiveStep("tts");
      } else if (msg.type === "error") {
        setError(new Error((msg as any).message || "An error occurred"));
        setIsProcessing(false);
      }
    });
    
    // Cleanup subscriptions only - WebSocket stays connected
    return () => {
      unsubscribeStatus();
      unsubscribeMessage();
    };
  }, []);

  const sendMessage = useCallback((msg: VoiceForgeMessage) => {
    websocketSingleton.sendMessage(msg);
  }, []);

  const handleRecordingStart = useCallback(() => {
    setIsRecording(true);
    setActiveStep("vad");
  }, []);

  const handleRecordingComplete = useCallback((blob: Blob) => {
    setIsRecording(false);
    setRecordedBlob(blob);
    setActiveStep("ready");
    setProcessingStatus("Recording complete. Click 'Process' to transcribe.");
  }, []);

  const handleProcessRecording = useCallback(() => {
    if (!recordedBlob) return;
    
    setIsProcessing(true);
    setActiveStep("stt");
    setProcessingStatus("Sending audio to backend...");
    setError(null);
    
    // Send audio to backend
    const reader = new FileReader();
    reader.onloadend = () => {
      const base64 = reader.result?.toString().split(",")[1];
      if (base64) {
        try {
          sendMessage({
            type: "stt_stream",
            data: { audio: base64 },
          });
          setProcessingStatus("Transcribing... (this may take a few seconds)");
        } catch (err) {
          setError(err instanceof Error ? err : new Error(String(err)));
          setIsProcessing(false);
        }
      }
    };
    reader.onerror = () => {
      setError(new Error("Failed to read audio file"));
      setIsProcessing(false);
    };
    reader.readAsDataURL(recordedBlob);
  }, [recordedBlob, sendMessage]);

  const handleProcessText = useCallback(() => {
    const trimmed = textInput.trim();
    if (!trimmed) return;
    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);
    setTextInput("");
    setActiveStep("llm");
    // TODO: Send to LLM/TTS pipeline when backend supports text input
  }, [textInput]);

  // Quick Actions handlers
  const handleVoiceClone = useCallback(() => {
    // Navigate to voice clone functionality
    window.open('/clone', '_blank') || alert('Voice Clone feature - Coming soon!');
  }, []);

  const handleBatchProcess = useCallback(() => {
    // Navigate to batch processing
    window.open('/batch', '_blank') || alert('Batch Process feature - Coming soon!');
  }, []);

  const handleTranslate = useCallback(() => {
    // Switch to translation mode or show translation UI
    setActiveMode('text');
    setTextInput(''); // Clear for translation input
    alert('Translation mode - Type text to translate!');
  }, []);

  const handleAnalytics = useCallback(() => {
    // Navigate to analytics
    window.open('/analytics', '_blank') || alert('Analytics feature - Coming soon!');
  }, []);

  return (
    <main className="min-h-screen p-4 md:p-6 lg:p-8">
      {/* Header */}
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl md:text-4xl font-bold neon-text mb-2">
              🎙️ VoiceForge Pro
            </h1>
            <p className="text-[var(--muted-foreground)]">
              Professional voice AI • 100% Local • Zero Latency
            </p>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 text-sm">
              <span className={`w-2 h-2 rounded-full ${
                status === "connected" ? "bg-[var(--neon-green)]" : "bg-yellow-500"
              }`} />
              <span className="text-[var(--muted-foreground)]">
                {status === "connected" ? "Connected" : status === "disconnected" ? "Disconnected" : "Connecting..."}
              </span>
            </div>
            <Button variant="outline" size="icon" className="neon-border">
              <Settings className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Voice Interface */}
        <div className="lg:col-span-2 space-y-6">
          {/* Mode Toggle */}
          <Tabs value={activeMode} onValueChange={(v: string) => setActiveMode(v as "voice" | "text")} className="w-full">
            <TabsList className="grid w-full grid-cols-2 glass-panel p-1">
              <TabsTrigger 
                value="voice" 
                className="flex items-center gap-2 data-[state=active]:bg-[var(--neon-cyan)]/20 data-[state=active]:text-[var(--neon-cyan)] data-[state=active]:border-b-2 data-[state=active]:border-[var(--neon-cyan)] data-[state=active]:shadow-[0_0_10px_rgba(0,240,255,0.3)] transition-all"
              >
                <Mic className="w-4 h-4" />
                Voice
              </TabsTrigger>
              <TabsTrigger 
                value="text" 
                className="flex items-center gap-2 data-[state=active]:bg-[var(--neon-cyan)]/20 data-[state=active]:text-[var(--neon-cyan)] data-[state=active]:border-b-2 data-[state=active]:border-[var(--neon-cyan)] data-[state=active]:shadow-[0_0_10px_rgba(0,240,255,0.3)] transition-all"
              >
                <Keyboard className="w-4 h-4" />
                Text
              </TabsTrigger>
            </TabsList>

            <TabsContent value="voice" className="mt-4 space-y-4">
              {/* Error Banner */}
              {error && (
                <ErrorBanner error={error} onDismiss={() => setError(null)} />
              )}
              
              {/* Audio Waveform */}
              <AudioWaveform isRecording={isRecording} />
              
              {/* Recording Controls */}
              <AudioRecorder
                onRecordingStart={handleRecordingStart}
                onRecordingComplete={handleRecordingComplete}
                maxDuration={60}
              />
              
              {/* Process Button - appears after recording */}
              {recordedBlob && !isProcessing && (
                <div className="glass-panel p-4 text-center">
                  <p className="text-sm text-[var(--muted-foreground)] mb-3">
                    {processingStatus || "Recording saved. Ready to process."}
                  </p>
                  <Button 
                    onClick={handleProcessRecording}
                    className="bg-gradient-to-r from-[var(--neon-cyan)] to-[var(--neon-magenta)] text-black font-medium hover:opacity-90"
                  >
                    <Zap className="w-4 h-4 mr-2" />
                    Process Recording
                  </Button>
                </div>
              )}
              
              {/* Processing Status */}
              {isProcessing && (
                <div className="glass-panel p-4 text-center">
                  <div className="flex items-center justify-center gap-2 mb-2">
                    <div className="w-4 h-4 border-2 border-[var(--neon-cyan)] border-t-transparent rounded-full animate-spin" />
                    <span className="text-[var(--neon-cyan)] font-medium">Processing...</span>
                  </div>
                  <p className="text-xs text-[var(--muted-foreground)]">{processingStatus}</p>
                </div>
              )}
            </TabsContent>

            <TabsContent value="text" className="mt-4">
              <div className="glass-panel p-4">
                <textarea
                  className="w-full h-32 bg-transparent border border-[var(--border)] rounded-lg p-3 text-[var(--foreground)] placeholder:text-[var(--muted-foreground)] focus:outline-none focus:border-[var(--primary)]"
                  placeholder="Type your message here..."
                  value={textInput}
                  onChange={(e) => setTextInput(e.target.value)}
                />
                <div className="flex justify-end mt-3">
                  <Button
                    onClick={handleProcessText}
                    disabled={!textInput.trim()}
                    className="bg-gradient-to-r from-[var(--neon-cyan)] to-[var(--neon-magenta)] text-black font-medium hover:opacity-90"
                  >
                    <Zap className="w-4 h-4 mr-2" />
                    Process
                  </Button>
                </div>
              </div>
            </TabsContent>
          </Tabs>

          {/* Pipeline Visualization */}
          <PipelineVisualizer activeStep={activeStep} />

          {/* Conversation History */}
          <div className="glass-panel p-4 min-h-[200px]">
            <h3 className="text-base font-semibold mb-4 text-[var(--foreground)]">
              Conversation
            </h3>
            <div className="space-y-3">
              {messages.length === 0 ? (
                <p className="text-[var(--muted-foreground)] text-center py-8">
                  Start speaking or typing to begin...
                </p>
              ) : (
                messages.map((msg, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className={`flex ${
                      msg.role === "user" ? "justify-end" : "justify-start"
                    }`}
                  >
                    <div
                      className={`max-w-[80%] p-3 rounded-2xl ${
                        msg.role === "user"
                          ? "bg-[var(--neon-cyan)]/20 border border-[var(--neon-cyan)]/50 text-right"
                          : "bg-[var(--muted)]/50 border border-[var(--border)] text-left"
                      }`}
                    >
                      <p className="text-sm leading-relaxed">{msg.content}</p>
                    </div>
                  </motion.div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Right Column - System Info */}
        <div className="space-y-6">
          <LatencyDisplay latency={latency} status={status} />
          {profile && (
            <div className="glass-panel p-4 text-xs text-[var(--muted-foreground)]">
              Quality: {currentQuality}
              {isLowEndDevice && " (low-end device)"}
            </div>
          )}
          <RealHardwareMetrics />
          
          {/* Quick Actions */}
          <div className="glass-panel p-4">
            <h3 className="text-base font-semibold mb-3 text-[var(--foreground)]">
              Quick Actions
            </h3>
            <div className="grid grid-cols-2 gap-2">
              <Button 
                variant="outline" 
                size="sm" 
                className="justify-start hover:bg-[var(--neon-cyan)]/10 hover:border-[var(--neon-cyan)]/50 transition-colors"
                onClick={handleVoiceClone}
              >
                🎤 Voice Clone
              </Button>
              <Button 
                variant="outline" 
                size="sm" 
                className="justify-start hover:bg-[var(--neon-cyan)]/10 hover:border-[var(--neon-cyan)]/50 transition-colors"
                onClick={handleBatchProcess}
              >
                📁 Batch Process
              </Button>
              <Button 
                variant="outline" 
                size="sm" 
                className="justify-start hover:bg-[var(--neon-cyan)]/10 hover:border-[var(--neon-cyan)]/50 transition-colors"
                onClick={handleTranslate}
              >
                🌍 Translate
              </Button>
              <Button 
                variant="outline" 
                size="sm" 
                className="justify-start hover:bg-[var(--neon-cyan)]/10 hover:border-[var(--neon-cyan)]/50 transition-colors"
                onClick={handleAnalytics}
              >
                📊 Analytics
              </Button>
            </div>
          </div>

          {/* Model Info */}
          <div className="glass-panel p-4">
            <h3 className="text-base font-semibold mb-3 text-[var(--foreground)]">
              Active Models
            </h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between items-center">
                <span className="text-[var(--muted-foreground)]">STT</span>
                <div className="flex items-center gap-2">
                  <span className={`font-medium ${
                    activeModels?.stt?.status === 'loaded' 
                      ? 'text-[var(--neon-cyan)]' 
                      : activeModels?.stt?.status === 'error'
                      ? 'text-red-400'
                      : 'text-yellow-400'
                  }`}>
                    {activeModels?.stt?.name || 'Loading...'}
                  </span>
                  {activeModels?.stt?.status === 'loaded' && (
                    <span className="w-2 h-2 rounded-full bg-[var(--neon-green)]" />
                  )}
                </div>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-[var(--muted-foreground)]">LLM</span>
                <div className="flex items-center gap-2">
                  <span className={`font-medium ${
                    activeModels?.llm?.status === 'available' 
                      ? 'text-[var(--neon-cyan)]' 
                      : 'text-yellow-400'
                  }`}>
                    {activeModels?.llm?.name || 'Loading...'}
                  </span>
                  {activeModels?.llm?.status === 'available' && (
                    <span className="w-2 h-2 rounded-full bg-[var(--neon-green)]" />
                  )}
                </div>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-[var(--muted-foreground)]">TTS</span>
                <div className="flex items-center gap-2">
                  <span className={`font-medium ${
                    activeModels?.tts?.status === 'loaded' 
                      ? 'text-[var(--neon-cyan)]' 
                      : activeModels?.tts?.status === 'error'
                      ? 'text-red-400'
                      : 'text-yellow-400'
                  }`}>
                    {activeModels?.tts?.name || 'Loading...'}
                  </span>
                  {activeModels?.tts?.status === 'loaded' && (
                    <span className="w-2 h-2 rounded-full bg-[var(--neon-green)]" />
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
