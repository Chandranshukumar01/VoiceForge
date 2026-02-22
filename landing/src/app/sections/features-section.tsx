'use client';

import { Mic, Volume2, Brain, Sparkles, Zap, Shield } from 'lucide-react';
import { FloatingElement } from '../components/floating-elements';
import { SectionHeader } from '../components/animated-header';
import { SpotlightCard } from '../components/spotlight-cards';

const FEATURES = [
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
];

export default function FeaturesSection() {
  return (
    <section id="features" className="py-24 px-4 bg-slate-900 relative">
      <div className="max-w-6xl mx-auto relative z-10">
        <SectionHeader
          title="Core Features"
          subtitle="Enterprise-grade AI capabilities running entirely on your infrastructure"
        />
        
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map((feature, i) => (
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
  );
}
