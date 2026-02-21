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
import { TiltCard, Card3D } from './components/tilt-cards';
import { motion } from 'framer-motion';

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

const WebLLMVoiceAgent = dynamic(() => import('./components/webllm-agent').then(m => ({ default: m.WebLLMVoiceAgent })), {
  ssr: false,
  loading: () => <div className="h-[600px] w-full bg-slate-900" />
});

function LoadingFallback() {
  return (
    <div className="h-full w-full flex items-center justify-center bg-slate-900">
      <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500" />
    </div>
  );
}

export default function HomePage() {
  return (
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
                Hyper-Platform 2025.5
              </span>
            </FloatingElement>
            
            <AnimatedHeader as="h1" className="text-6xl md:text-7xl lg:text-8xl font-bold mb-6">
              VoiceForge
            </AnimatedHeader>
            
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.5 }}
              className="text-xl md:text-2xl text-slate-300 mb-8 max-w-3xl mx-auto"
            >
              Universal AI Communication Platform with{' '}
              <span className="text-cyan-400">WebGPU</span>,{' '}
              <span className="text-purple-400">Neural Networks</span> &{' '}
              <span className="text-pink-400">3D Immersion</span>
            </motion.p>
            
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.7 }}
              className="flex flex-wrap justify-center gap-4"
            >
              <GradientButton href="#features" size="lg" icon={<ArrowRight className="w-5 h-5" />}>
                Explore Features
              </GradientButton>
              <GradientButton href="https://github.com" variant="secondary" size="lg" icon={<Github className="w-5 h-5" />}>
                View on GitHub
              </GradientButton>
            </motion.div>
          </motion.div>
          
          {/* Floating badges */}
          <div className="absolute left-10 top-1/3 hidden lg:block">
            <FloatingElement delay={1}>
              <GlassCard className="w-48">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
                    <Mic className="w-5 h-5 text-blue-400" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-white">STT</p>
                    <p className="text-xs text-slate-400">0.73s latency</p>
                  </div>
                </div>
              </GlassCard>
            </FloatingElement>
          </div>
          
          <div className="absolute right-10 top-1/2 hidden lg:block">
            <FloatingElement delay={2}>
              <GlassCard className="w-48">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-purple-500/20 flex items-center justify-center">
                    <Brain className="w-5 h-5 text-purple-400" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-white">AI Models</p>
                    <p className="text-xs text-slate-400">209 tests passing</p>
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
            title="Neural Networks"
            subtitle="Real-time visualization showing how VoiceForge processes audio through 5 layers of deep learning"
          />
          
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
            title="WebGPU Audio"
            subtitle="Real-time audio visualization with frequency analysis and 1 million particle effects"
          />
          
          <GlassCard className="h-[500px]" glowColor="from-cyan-500/20 via-blue-500/20 to-purple-500/20">
            <Suspense fallback={<LoadingFallback />}>
              <AudioCanvas />
            </Suspense>
          </GlassCard>
          
          <p className="text-center text-slate-500 text-sm mt-4">
            Allow microphone access for real-time visualization
          </p>
        </div>
      </section>

      {/* WebLLM Voice Agent Section - February 2026 */}
      <section className="py-24 px-4 bg-slate-950 relative">
        <div className="max-w-6xl mx-auto relative z-10">
          <SectionHeader
            title="WebLLM AI Agent"
            subtitle="Run Llama 3.2 3B entirely in your browser with WebGPU acceleration - zero server costs, 100% private"
          />
          
          <div className="mb-6 flex justify-center gap-4">
            {['WebLLM', 'WebGPU', 'Llama 3.2', 'Streaming'].map((tech) => (
              <span key={tech} className="px-3 py-1 bg-blue-500/10 border border-blue-500/30 rounded-full text-xs text-blue-400 font-medium">
                {tech}
              </span>
            ))}
          </div>
          
          <Suspense fallback={<LoadingFallback />}>
            <WebLLMVoiceAgent />
          </Suspense>
          
          <p className="text-center text-slate-500 text-sm mt-4">
            First load downloads ~2.2GB model. Subsequent loads are instant from cache.
          </p>
        </div>
      </section>
      
      {/* 3D Navigation Section */}
      <section className="py-24 px-4 relative">
        <div className="max-w-6xl mx-auto relative z-10">
          <SectionHeader
            title="VoiceForge 3D"
            subtitle="Navigate through the three-tier architecture using WASD or arrow keys"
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
              { icon: Mic, title: 'Speech-to-Text', desc: 'Whisper-base with CUDA acceleration. 0.73s latency.', color: 'blue' },
              { icon: Volume2, title: 'Text-to-Speech', desc: 'Kokoro 82M model. High-quality neural voices.', color: 'purple' },
              { icon: Brain, title: 'Voice Agent', desc: 'Conversational AI with Llama 3.2. Natural interactions.', color: 'green' },
              { icon: Sparkles, title: 'Emotion AI', desc: 'ConvNeXt-based detection. Real-time sentiment analysis.', color: 'pink' },
              { icon: Zap, title: 'GPU Optimized', desc: 'CUDA-accelerated with INT8 quantization.', color: 'yellow' },
              { icon: Shield, title: 'Privacy First', desc: 'Local processing. Your data never leaves.', color: 'red' },
            ].map((feature, i) => (
              <FloatingElement key={feature.title} delay={i * 0.2}>
                <GlassCard>
                  <div className={`w-12 h-12 rounded-xl bg-${feature.color}-500/20 flex items-center justify-center mb-4`}>
                    <feature.icon className={`w-6 h-6 text-${feature.color}-400`} />
                  </div>
                  <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
                  <p className="text-slate-400 text-sm">{feature.desc}</p>
                </GlassCard>
              </FloatingElement>
            ))}
          </div>
        </div>
      </section>
      
      {/* Scroll 3D Section */}
      <Scroll3DSection />
      
      {/* CTA Section */}
      <section className="py-24 px-4 relative">
        <div className="max-w-4xl mx-auto text-center relative z-10">
          <AnimatedHeader as="h2" className="text-4xl md:text-5xl font-bold mb-6">
            Ready to Deploy?
          </AnimatedHeader>
          <p className="text-slate-400 text-lg mb-8">
            Join thousands of developers building the future of AI communication.
          </p>
          <GradientButton size="lg" icon={<Github className="w-5 h-5" />}>
            Get Started Free
          </GradientButton>
        </div>
      </section>
      
      {/* Footer */}
      <footer className="py-12 px-4 border-t border-slate-800 bg-slate-950 relative z-10">
        <div className="max-w-6xl mx-auto flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="text-slate-400">
            © 2026 VoiceForge. Open source under MIT license.
          </div>
          <div className="flex gap-6">
            <a href="#" className="text-slate-400 hover:text-white transition-colors">Documentation</a>
            <a href="#" className="text-slate-400 hover:text-white transition-colors">API Reference</a>
            <a href="#" className="text-slate-400 hover:text-white transition-colors">GitHub</a>
          </div>
        </div>
      </footer>
    </main>
  );
}
