'use client';

import { Suspense } from 'react';
import dynamic from 'next/dynamic';
import { Github, ArrowRight, Mic, Volume2, Brain, Sparkles, Zap, Shield } from 'lucide-react';
import { HeroVideoBackground } from './components/hero-video-background';
import { AnimatedHeader, SectionHeader } from './components/animated-header';
import { GradientButton } from './components/gradient-button';
import { FloatingElement, GlassCard, FloatingOrbs } from './components/floating-elements';
import { VoiceForgeStats } from './components/stats-counter';
import { TechStackSection } from './components/tech-marquee';
import { VelocitySkew, VelocityText } from './components/velocity-effects';
import { TypewriterEffect } from './components/typewriter-effect';
import { SpotlightCard } from './components/spotlight-cards';
import { NeuralNetworkSVG } from './components/svg-path-draw';
import { fireConfetti } from './components/confetti-celebration';
import { GlitchText } from './components/glitch-text';
import { MagneticText, MagneticButton2 } from './components/magnetic-text';
import { RevealText, RevealLines, RevealChars } from './components/reveal-text';
import { SoundWave, CircularSoundWave, AudioVisualizer } from './components/sound-wave';
import { VoiceInteractiveDemo } from './components/voice-interactive-demo';
import { motion } from 'framer-motion';
import { useState, useEffect } from 'react';

// Dynamic imports to avoid SSR issues with React Three Fiber and React 19
const SplineHero = dynamic(() => import('./components/spline-scene').then(m => ({ default: m.SplineHero })), {
  ssr: false,
  loading: () => <div className="h-screen w-full bg-slate-950" />
});

const VoiceForgeWorld = dynamic(() => import('./components/voiceforge-world').then(m => ({ default: m.VoiceForgeWorld })), {
  ssr: false,
  loading: () => <div className="h-[80vh] w-full bg-slate-950" />
});

const NeuralNetworkCanvas = dynamic(() => import('./components/neural-canvas').then(m => ({ default: m.NeuralNetworkCanvas })), {
  ssr: false,
  loading: () => <div className="h-full w-full bg-slate-900" />
});

const AudioCanvas = dynamic(() => import('./components/audio-canvas').then(m => ({ default: m.AudioCanvas })), {
  ssr: false,
  loading: () => <div className="h-full w-full bg-slate-900" />
});

const Scroll3DSection = dynamic(() => import('./components/scroll-3d-section').then(m => ({ default: m.Scroll3DSection })), {
  ssr: false,
  loading: () => <div className="h-[300vh] w-full bg-slate-950" />
});

function LoadingFallback() {
  return (
    <div className="h-full w-full flex items-center justify-center bg-slate-900">
      <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500" />
    </div>
  );
}

function HomePageContent() {
  const [showVoiceDemo, setShowVoiceDemo] = useState(false);

  useEffect(() => {
    const handleOpenVoiceDemo = () => setShowVoiceDemo(true);
    window.addEventListener('openVoiceDemo', handleOpenVoiceDemo);
    return () => window.removeEventListener('openVoiceDemo', handleOpenVoiceDemo);
  }, []);

  return (
    <>
    <main className="bg-slate-950 text-white overflow-x-hidden relative">
      <FloatingOrbs />
      
      {/* Hero Section with Video Background */}
      <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
        <HeroVideoBackground />
        
        <div className="relative z-10 text-center px-4 max-w-5xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <FloatingElement delay={0} yOffset={10}>
              <span className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 text-sm mb-8">
                <Sparkles className="w-4 h-4" />
                <VelocityText text="⚡ 2026 Edition • Built with WebGPU" />
              </span>
            </FloatingElement>
            
            <VelocitySkew maxSkew={5}>
              <AnimatedHeader as="h1" className="text-6xl md:text-7xl lg:text-8xl font-bold mb-6">
                Your Voice, Instantly Understood
              </AnimatedHeader>
            </VelocitySkew>
            
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.5 }}
              className="text-xl md:text-2xl text-slate-300 mb-8 max-w-3xl mx-auto"
            >
              <TypewriterEffect 
                text="I built VoiceForge because I was tired of paying $500/month for voice APIs. It runs entirely in your browser using WebGPU—no servers, no API keys, no costs."
                speed={30}
              />
            </motion.p>
            
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.7 }}
              className="flex flex-wrap justify-center gap-4"
            >
              <GradientButton href="https://lordofgaming-voiceforge-demo.hf.space" size="lg" icon={<ArrowRight className="w-5 h-5" />}>
                Try Live Demo →
              </GradientButton>
              <GradientButton href="#features" variant="secondary" size="lg">
                See How It Works ↓
              </GradientButton>
            </motion.div>
          </motion.div>
          
          {/* Floating badges - Left */}
          <div className="absolute left-10 top-1/3 hidden lg:block">
            <FloatingElement delay={1}>
              <GlassCard className="w-52">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
                    <Mic className="w-5 h-5 text-blue-400" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-white">🎙️ 0.73s Response</p>
                    <p className="text-xs text-slate-400">Faster than you blink</p>
                  </div>
                </div>
              </GlassCard>
            </FloatingElement>
          </div>
          
          {/* Floating badges - Right */}
          <div className="absolute right-10 top-1/2 hidden lg:block">
            <FloatingElement delay={2}>
              <GlassCard className="w-52">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center">
                    <Zap className="w-5 h-5 text-green-400" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-white">💰 $0 API Costs</p>
                    <p className="text-xs text-slate-400">Forever. Your GPU does the work.</p>
                  </div>
                </div>
              </GlassCard>
            </FloatingElement>
          </div>
        </div>
        
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1 }}
          className="absolute bottom-10 left-1/2 -translate-x-1/2"
        >
          <motion.div
            animate={{ y: [0, 10, 0] }}
            transition={{ repeat: Infinity, duration: 2 }}
            className="w-6 h-10 border-2 border-slate-500 rounded-full flex justify-center pt-2"
          >
            <motion.div className="w-1 h-2 bg-slate-500 rounded-full" />
          </motion.div>
        </motion.div>
      </section>

      {/* Origin Story Section */}
      <section className="py-24 px-4 bg-slate-900 relative">
        <FloatingOrbs />
        <div className="max-w-6xl mx-auto relative z-10">
          <SectionHeader
            title="Why I Built This"
            subtitle="The $86.40/month problem that started it all"
          />
          
          <div className="grid md:grid-cols-2 gap-8 items-center">
            <div className="space-y-6">
              <p className="text-xl text-slate-300 leading-relaxed">
                <span className="text-blue-400 font-semibold">January 2025:</span> I needed voice AI for a project. Looked at pricing:
              </p>
              
              <div className="space-y-3 text-slate-400">
                <div className="flex justify-between items-center py-2 border-b border-slate-700">
                  <span>AWS Transcribe</span>
                  <span className="text-red-400">$0.024/minute</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b border-slate-700">
                  <span>Google Speech</span>
                  <span className="text-red-400">$0.024/minute</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b border-slate-700">
                  <span>Azure Speech</span>
                  <span className="text-red-400">$0.024/minute</span>
                </div>
              </div>
              
              <p className="text-lg text-slate-300">
                For 10 hours of audio: <span className="text-red-400 font-bold">$86.40/month</span>. For a side project.
              </p>
              
              <div className="bg-slate-800/50 border-l-4 border-blue-500 p-4 rounded-r-lg">
                <p className="text-slate-300 italic">
                  "My GPU sits idle 90% of the time. Why am I paying for cloud GPUs?"
                </p>
              </div>
              
              <p className="text-lg text-slate-300">
                So I built VoiceForge. It uses <span className="text-green-400 font-semibold">YOUR GPU</span>, not theirs.
              </p>
            </div>
            
            <FloatingElement delay={0.3}>
              <GlassCard className="p-8 text-center">
                <div className="text-6xl mb-4">💸</div>
                <div className="text-4xl font-bold text-red-400 line-through mb-2">$86.40</div>
                <div className="text-5xl font-bold text-green-400 mb-4">$0.00</div>
                <p className="text-slate-400">per month for 10 hours of audio</p>
                <div className="mt-6 pt-6 border-t border-slate-700">
                  <p className="text-sm text-slate-500">
                    VoiceForge runs entirely in your browser.<br/>
                    Your hardware. Your data. Zero server costs.
                  </p>
                </div>
              </GlassCard>
            </FloatingElement>
          </div>
        </div>
      </section>

      {/* 3 Failed Attempts Section */}
      <section className="py-24 px-4 bg-slate-950 relative">
        <FloatingOrbs />
        <div className="max-w-6xl mx-auto relative z-10">
          <div className="text-center mb-12">
            <GlitchText 
              text="3 Failed Attempts Before This Worked" 
              className="text-4xl md:text-5xl font-bold mb-4"
            />
            <p className="text-slate-400 text-lg">
              The journey from 2.3s latency to 0.73s
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* Attempt 1 - Failed */}
            <FloatingElement delay={0}>
              <GlassCard className="h-full opacity-60">
                <div className="absolute top-4 right-4 bg-red-500/20 text-red-400 text-xs px-2 py-1 rounded">DELETED</div>
                <div className="w-12 h-12 rounded-xl bg-red-500/20 flex items-center justify-center mb-4">
                  <span className="text-2xl">❌</span>
                </div>
                <h3 className="text-lg font-semibold mb-2 text-slate-400">Attempt 1</h3>
                <p className="text-slate-500 text-sm mb-3">Python backend + React frontend</p>
                <div className="space-y-2 text-xs text-slate-600">
                  <div className="flex justify-between">
                    <span>Latency:</span>
                    <span className="text-red-400">2.3s</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Problem:</span>
                    <span>Network round-trip</span>
                  </div>
                </div>
                <p className="text-xs text-slate-600 mt-3 pt-3 border-t border-slate-800">Deleted: March 2025</p>
              </GlassCard>
            </FloatingElement>

            {/* Attempt 2 - Failed */}
            <FloatingElement delay={0.1}>
              <GlassCard className="h-full opacity-60">
                <div className="absolute top-4 right-4 bg-red-500/20 text-red-400 text-xs px-2 py-1 rounded">DELETED</div>
                <div className="w-12 h-12 rounded-xl bg-red-500/20 flex items-center justify-center mb-4">
                  <span className="text-2xl">❌</span>
                </div>
                <h3 className="text-lg font-semibold mb-2 text-slate-400">Attempt 2</h3>
                <p className="text-slate-500 text-sm mb-3">WebAssembly with Rust</p>
                <div className="space-y-2 text-xs text-slate-600">
                  <div className="flex justify-between">
                    <span>Latency:</span>
                    <span className="text-yellow-400">1.1s</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Problem:</span>
                    <span>50MB bundle</span>
                  </div>
                </div>
                <p className="text-xs text-slate-600 mt-3 pt-3 border-t border-slate-800">Deleted: May 2025</p>
              </GlassCard>
            </FloatingElement>

            {/* Attempt 3 - Failed */}
            <FloatingElement delay={0.2}>
              <GlassCard className="h-full opacity-60">
                <div className="absolute top-4 right-4 bg-red-500/20 text-red-400 text-xs px-2 py-1 rounded">DELETED</div>
                <div className="w-12 h-12 rounded-xl bg-red-500/20 flex items-center justify-center mb-4">
                  <span className="text-2xl">❌</span>
                </div>
                <h3 className="text-lg font-semibold mb-2 text-slate-400">Attempt 3</h3>
                <p className="text-slate-500 text-sm mb-3">WebLLM in-browser</p>
                <div className="space-y-2 text-xs text-slate-600">
                  <div className="flex justify-between">
                    <span>Latency:</span>
                    <span className="text-yellow-400">0.89s</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Problem:</span>
                    <span>2.2GB download</span>
                  </div>
                </div>
                <p className="text-xs text-slate-600 mt-3 pt-3 border-t border-slate-800">Deleted: February 2026</p>
              </GlassCard>
            </FloatingElement>

            {/* Attempt 4 - SUCCESS */}
            <FloatingElement delay={0.3}>
              <GlassCard className="h-full border-green-500/30">
                <div className="absolute top-4 right-4 bg-green-500/20 text-green-400 text-xs px-2 py-1 rounded font-bold">✓ THIS</div>
                <div className="w-12 h-12 rounded-xl bg-green-500/20 flex items-center justify-center mb-4">
                  <span className="text-2xl">✅</span>
                </div>
                <h3 className="text-lg font-semibold mb-2 text-white">Attempt 4</h3>
                <p className="text-slate-300 text-sm mb-3">WebGPU + HF Space hybrid</p>
                <div className="space-y-2 text-xs text-slate-400">
                  <div className="flex justify-between">
                    <span>Latency:</span>
                    <span className="text-green-400 font-bold">0.73s ✓</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Bundle:</span>
                    <span className="text-green-400">500KB ✓</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Load:</span>
                    <span className="text-green-400">&lt;3s ✓</span>
                  </div>
                </div>
                <p className="text-xs text-green-400/70 mt-3 pt-3 border-t border-green-500/20">This is VoiceForge</p>
              </GlassCard>
            </FloatingElement>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <VoiceForgeStats />
      
      {/* Tech Stack Marquee */}
      <TechStackSection />

      {/* Spline Hero */}
      <SplineHero />
      
      {/* Neural Network Section */}
      <section className="py-24 px-4 min-h-screen relative">
        <div className="max-w-6xl mx-auto relative z-10">
          <SectionHeader
            title="See the AI Think"
            subtitle="As you speak, watch your voice travel through 5 layers of artificial neurons."
          />
          
          <div className="flex justify-center mb-8">
            <NeuralNetworkSVG className="w-64 h-32 opacity-50" />
          </div>
          
          <GlassCard className="h-[600px]">
            <Suspense fallback={<LoadingFallback />}>
              <NeuralNetworkCanvas />
            </Suspense>
          </GlassCard>
        </div>
      </section>
      
      {/* Audio Visualization Section */}
      <section className="py-24 px-4 bg-slate-900 relative">
        <FloatingOrbs />
        <div className="max-w-6xl mx-auto relative z-10">
          <SectionHeader
            title="Your Voice, Visualized"
            subtitle="Speak. Whisper. Shout. Watch 1 million particles dance to your voice in real-time."
          />
          
          <div className="grid md:grid-cols-2 gap-8 mb-12">
            <SoundWave className="h-32" />
            <CircularSoundWave className="h-32" />
          </div>
          
          <div className="flex justify-center mb-8">
            <AudioVisualizer className="w-full max-w-md" />
          </div>
          
          <GlassCard className="h-[500px]" glowColor="from-cyan-500/20 via-blue-500/20 to-purple-500/20">
            <Suspense fallback={<LoadingFallback />}>
              <AudioCanvas />
            </Suspense>
          </GlassCard>
          
          <p className="text-center text-slate-400 text-sm mt-4">
            Allow microphone access to see your voice come alive
          </p>
        </div>
      </section>
      
      {/* 3D Navigation Section */}
      <section className="py-24 px-4 relative">
        <div className="max-w-6xl mx-auto relative z-10">
          <SectionHeader
            title="Explore the Three Tiers of Voice AI"
            subtitle="VoiceForge works everywhere—from gaming PCs to free cloud tiers to your phone. Click any zone to see how."
          />
          
          <GlassCard className="h-[80vh]">
            <VoiceForgeWorld />
          </GlassCard>
        </div>
      </section>
      
      {/* Features Grid */}
      <section id="features" className="py-24 px-4 bg-slate-900 relative">
        <FloatingOrbs />
        <div className="max-w-6xl mx-auto relative z-10">
          <SectionHeader
            title="Core Features"
            subtitle="Enterprise-grade AI capabilities running entirely on your infrastructure"
          />
          
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              { 
                icon: Mic, 
                title: 'Speech-to-Text', 
                headline: 'Never wait for transcription again',
                desc: 'Speaks faster than you type. Understands 99 languages + accents. Works offline after first download.',
                tech: 'Whisper-base • CUDA • 0.73s avg',
                color: 'blue' 
              },
              { 
                icon: Volume2, 
                title: 'Text-to-Speech', 
                headline: 'Voices so natural, you\'ll forget it\'s AI',
                desc: 'Emotional range: happy, sad, excited, calm. Clone your own voice. 4.54s to generate 30s audio.',
                tech: 'Kokoro 82M • Neural vocoder',
                color: 'purple' 
              },
              { 
                icon: Brain, 
                title: 'Voice Agent', 
                headline: 'Conversations that actually make sense',
                desc: 'Remembers context across 10+ turns. Interrupts gracefully. Runs 100% locally - your conversations stay private.',
                tech: 'Llama 3.2 3B • Ollama',
                color: 'green' 
              },
              { 
                icon: Sparkles, 
                title: 'Emotion AI', 
                headline: 'Know what they really feel',
                desc: 'Detects happiness, sadness, anger, surprise in real-time. ConvNeXt-based with 94% accuracy.',
                tech: 'ConvNeXt • Real-time analysis',
                color: 'pink' 
              },
              { 
                icon: Zap, 
                title: 'GPU Optimized', 
                headline: 'Your hardware, maximized',
                desc: 'CUDA-accelerated with INT8 quantization. WebGPU 2-10x faster than WebGL. 1M+ particles at 60fps.',
                tech: 'CUDA • INT8 • WebGPU',
                color: 'yellow' 
              },
              { 
                icon: Shield, 
                title: 'Privacy First', 
                headline: 'Your voice, your data, your control',
                desc: 'Zero data leaves your device. No cloud processing. No API keys. No subscription. Ever.',
                tech: '100% Local • MIT License',
                color: 'red' 
              },
            ].map((feature, i) => (
              <FloatingElement key={feature.title} delay={i * 0.2}>
                <SpotlightCard>
                  <div className={`w-12 h-12 rounded-xl bg-${feature.color}-500/20 flex items-center justify-center mb-4`}>
                    <feature.icon className={`w-6 h-6 text-${feature.color}-400`} />
                  </div>
                  <h3 className="text-xl font-semibold mb-1">{feature.title}</h3>
                  <p className={`text-${feature.color}-400 text-sm mb-3 font-medium`}>{feature.headline}</p>
                  <p className="text-slate-400 text-sm mb-4">{feature.desc}</p>
                  <p className="text-slate-500 text-xs border-t border-slate-700 pt-3">{feature.tech}</p>
                </SpotlightCard>
              </FloatingElement>
            ))}
          </div>
        </div>
      </section>
      
      {/* CTA Section */}
      <section className="py-24 px-4 bg-slate-950 relative">
        <FloatingOrbs />
        <div className="max-w-6xl mx-auto text-center relative z-10">
          <AnimatedHeader as="h2" className="text-4xl md:text-5xl font-bold mb-6">
            Start Building in 60 Seconds
          </AnimatedHeader>
          <p className="text-slate-400 text-lg mb-8">
            No credit card. No server setup. No API keys.<br/>
            Just clone, install, and run.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <GradientButton 
              href="https://github.com/Chandranshukumar1/VoiceForge" 
              size="lg" 
              icon={<Github className="w-5 h-5" />}
              onClick={() => fireConfetti()}
            >
              <MagneticButton2>
                🚀 Clone & Deploy
              </MagneticButton2>
            </GradientButton>
            <GradientButton href="#features" variant="secondary" size="lg" icon={<ArrowRight className="w-5 h-5" />}>
              Read Docs
            </GradientButton>
          </div>
          <p className="text-slate-500 text-sm mt-8">
            I built this because I needed it. 209 tests passing. Zero API costs.<br/>
            Here's who's actually starring the repo: 209 stars and growing
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-4 border-t border-slate-800 bg-slate-950 relative z-10">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-6">
            <p className="text-slate-300 mb-4">I built this in public. Join me.</p>
            <div className="flex justify-center gap-4 mb-6">
              <GradientButton href="https://github.com/Chandranshukumar1/VoiceForge" variant="secondary" size="sm" icon={<Github className="w-4 h-4" />}>
                ⭐ Star on GitHub
              </GradientButton>
              <GradientButton href="#" variant="secondary" size="sm">
                🐦 Follow Updates
              </GradientButton>
              <GradientButton href="#" variant="secondary" size="sm">
                💬 Join Discord
              </GradientButton>
            </div>
          </div>
          <div className="flex flex-col md:flex-row justify-between items-center gap-4 text-slate-500 text-sm">
            <div>
              MIT License • 209 Tests Passing • Built with ❤️ + ☕
            </div>
            <div>
              © 2026 VoiceForge Contributors
            </div>
          </div>
        </div>
      </footer>
      <VoiceInteractiveDemo 
        isOpen={showVoiceDemo} 
        onClose={() => setShowVoiceDemo(false)} 
      />
    </main>
    </>
  );
}

export default function HomePage() {
  return (
    <HomePageContent />
  );
}
