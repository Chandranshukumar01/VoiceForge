"use client";

import { useState, useCallback } from "react";
import { motion } from "framer-motion";
import { Mic, Keyboard, Settings, Activity, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { AudioWaveform } from "@/components/audio/AudioWaveform";
import { AudioRecorder } from "@/components/audio/AudioRecorder";
import { useWebSocket } from "@/hooks/useWebSocket";

// Pipeline visualization component
function PipelineVisualizer({ activeStep }: { activeStep: string }) {
  const steps = [
    { id: "vad", label: "VAD", icon: "🎤", desc: "Voice Activity" },
    { id: "stt", label: "STT", icon: "📝", desc: "Speech-to-Text" },
    { id: "llm", label: "LLM", icon: "🧠", desc: "Processing" },
    { id: "tts", label: "TTS", icon: "🔊", desc: "Text-to-Speech" },
  ];

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between">
        {steps.map((step, index) => (
          <div key={step.id} className="flex items-center">
            <motion.div
              className={`flex flex-col items-center p-3 rounded-xl transition-all duration-300 ${
                activeStep === step.id
                  ? "bg-[var(--primary)]/20 border border-[var(--primary)]/50"
                  : "bg-[var(--muted)]/30"
              }`}
              animate={
                activeStep === step.id
                  ? { scale: 1.05, boxShadow: "0 0 20px rgba(0, 240, 255, 0.3)" }
                  : { scale: 1 }
              }
            >
              <span className="text-2xl mb-1">{step.icon}</span>
              <span className="text-xs font-medium text-[var(--foreground)]">
                {step.label}
              </span>
              <span className="text-[10px] text-[var(--muted-foreground)]">
                {step.desc}
              </span>
            </motion.div>
            
            {index < steps.length - 1 && (
              <div className="w-8 h-px bg-gradient-to-r from-[var(--primary)]/50 to-[var(--secondary)]/50 mx-2" />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

// System metrics component
function SystemMetrics({ latency }: { latency: number }) {
  return (
    <div className="glass-panel p-4 space-y-3">
      <div className="flex items-center gap-2 mb-4">
        <Activity className="w-4 h-4 text-[var(--primary)]" />
        <span className="text-sm font-medium">System Metrics</span>
      </div>
      
      <div className="space-y-2">
        <div className="flex justify-between text-sm">
          <span className="text-[var(--muted-foreground)]">Latency</span>
          <span className="font-mono text-[var(--neon-green)]">
            {latency}ms
          </span>
        </div>
        <div className="h-2 bg-[var(--muted)] rounded-full overflow-hidden">
          <motion.div
            className="h-full bg-gradient-to-r from-[var(--neon-green)] to-[var(--primary)]"
            initial={{ width: 0 }}
            animate={{ width: `${Math.min((latency / 500) * 100, 100)}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 pt-2">
        <div className="bg-[var(--muted)]/30 rounded-lg p-2 text-center">
          <div className="text-xs text-[var(--muted-foreground)]">GPU</div>
          <div className="text-sm font-medium text-[var(--neon-cyan)]">RTX 4090</div>
        </div>
        <div className="bg-[var(--muted)]/30 rounded-lg p-2 text-center">
          <div className="text-xs text-[var(--muted-foreground)]">Status</div>
          <div className="text-sm font-medium text-[var(--neon-green)]">Online</div>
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
  
  // WebSocket connection
  const { status, latency, sendMessage } = useWebSocket({
    url: "ws://localhost:8000/ws/transcription/client-001",
    onMessage: (msg) => {
      if (msg.type === "transcription") {
        setActiveStep("llm");
        setMessages((prev) => [...prev, { role: "user", content: msg.data?.text || "" }]);
      } else if (msg.type === "audio_chunk") {
        setActiveStep("tts");
      }
    },
    onConnect: () => {
      console.log("Connected to VoiceForge backend");
    },
    onDisconnect: () => {
      console.log("Disconnected from backend");
    },
  });

  const handleRecordingStart = useCallback(() => {
    setIsRecording(true);
    setActiveStep("vad");
  }, []);

  const handleRecordingComplete = useCallback((blob: Blob) => {
    setIsRecording(false);
    setActiveStep("stt");
    
    // Send audio to backend
    const reader = new FileReader();
    reader.onloadend = () => {
      const base64 = reader.result?.toString().split(",")[1];
      if (base64) {
        sendMessage({
          type: "stt_stream",
          data: { audio: base64 },
        });
      }
    };
    reader.readAsDataURL(blob);
  }, [sendMessage]);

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
                {status === "connected" ? "Connected" : "Connecting..."}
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
            <TabsList className="grid w-full grid-cols-2 glass-panel">
              <TabsTrigger value="voice" className="flex items-center gap-2">
                <Mic className="w-4 h-4" />
                Voice
              </TabsTrigger>
              <TabsTrigger value="text" className="flex items-center gap-2">
                <Keyboard className="w-4 h-4" />
                Text
              </TabsTrigger>
            </TabsList>

            <TabsContent value="voice" className="mt-4 space-y-4">
              {/* Audio Waveform */}
              <AudioWaveform isRecording={isRecording} />
              
              {/* Recording Controls */}
              <AudioRecorder
                onRecordingStart={handleRecordingStart}
                onRecordingComplete={handleRecordingComplete}
                maxDuration={60}
              />
            </TabsContent>

            <TabsContent value="text" className="mt-4">
              <div className="glass-panel p-4">
                <textarea
                  className="w-full h-32 bg-transparent border border-[var(--border)] rounded-lg p-3 text-[var(--foreground)] placeholder:text-[var(--muted-foreground)] focus:outline-none focus:border-[var(--primary)]"
                  placeholder="Type your message here..."
                />
                <div className="flex justify-end mt-3">
                  <Button className="bg-gradient-to-r from-[var(--primary)] to-[var(--secondary)] text-black font-medium">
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
            <h3 className="text-sm font-medium mb-4 text-[var(--muted-foreground)]">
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
                          ? "bg-[var(--primary)]/20 border border-[var(--primary)]/30"
                          : "bg-[var(--muted)]/30"
                      }`}
                    >
                      <p className="text-sm">{msg.content}</p>
                    </div>
                  </motion.div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Right Column - System Info */}
        <div className="space-y-6">
          <SystemMetrics latency={latency} />
          
          {/* Quick Actions */}
          <div className="glass-panel p-4">
            <h3 className="text-sm font-medium mb-3 text-[var(--muted-foreground)]">
              Quick Actions
            </h3>
            <div className="grid grid-cols-2 gap-2">
              <Button variant="outline" size="sm" className="justify-start">
                🎤 Voice Clone
              </Button>
              <Button variant="outline" size="sm" className="justify-start">
                📁 Batch Process
              </Button>
              <Button variant="outline" size="sm" className="justify-start">
                🌍 Translate
              </Button>
              <Button variant="outline" size="sm" className="justify-start">
                📊 Analytics
              </Button>
            </div>
          </div>

          {/* Model Info */}
          <div className="glass-panel p-4">
            <h3 className="text-sm font-medium mb-3 text-[var(--muted-foreground)]">
              Active Models
            </h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-[var(--muted-foreground)]">STT</span>
                <span className="text-[var(--neon-cyan)]">Whisper Large v3</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--muted-foreground)]">LLM</span>
                <span className="text-[var(--neon-cyan)]">Llama 3.2 70B</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--muted-foreground)]">TTS</span>
                <span className="text-[var(--neon-cyan)]">Kokoro 82M</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
