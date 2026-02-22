'use client';

import { Github, ArrowRight } from 'lucide-react';
import { GradientButton } from '../components/gradient-button';
import { AnimatedHeader } from '../components/animated-header';

export default function CTASection() {
  const fireConfetti = () => {
    // Confetti logic
  };

  return (
    <section className="py-24 px-4 bg-slate-950 relative">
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
            href="https://github.com/Chandranshukumar01/VoiceForge" 
            size="lg" 
            icon={<Github className="w-5 h-5" />}
            onClick={fireConfetti}
          >
            🚀 Clone & Deploy
          </GradientButton>
          <GradientButton href="#features" variant="secondary" size="lg" icon={<ArrowRight className="w-5 h-5" />}>
            Read Docs
          </GradientButton>
        </div>
        <p className="text-slate-500 text-sm mt-8">
          I built this because I needed it. 209 tests passing. Zero API costs.<br/>
          Here&apos;s who&apos;s actually starring the repo: 209 stars and growing
        </p>
      </div>
    </section>
  );
}
