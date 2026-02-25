'use client';

import { Suspense, lazy, useState } from 'react';
import Link from 'next/link';
import nextDynamic from 'next/dynamic';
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
import { RevealLines, RevealChars } from './components/reveal-text';
import { SoundWave, CircularSoundWave, AudioVisualizer } from './components/sound-wave';
import { ErrorBoundary } from './components/error-boundary';
import { RouteChooserDialog } from './components/RouteChooserDialog';
import { ModelDownloadManager } from './components/ModelDownloadManager';
import { ApiStatus } from './components/api-status';
import { motion } from 'framer-motion';

const HeavyFallback = () => (
  <div className="flex items-center justify-center h-full min-h-[40vh] w-full bg-slate-900/80 rounded-lg text-slate-400 text-sm">
    Component unavailable
  </div>
);

// Dynamic imports to avoid SSR issues with React Three Fiber and React 19
const SplineHero = nextDynamic(() => import('./components/spline-scene').then(m => ({ default: m.SplineHero })), {
  ssr: false,
  loading: () => <div className="h-screen w-full bg-slate-950" />
});

const VoiceForgeWorld = nextDynamic(() => import('./components/voiceforge-world').then(m => ({ default: m.VoiceForgeWorld })), {
  ssr: false,
  loading: () => <div className="h-[80vh] w-full bg-slate-950" />
});

const NeuralNetworkCanvas = nextDynamic(() => import('./components/neural-canvas').then(m => ({ default: m.NeuralNetworkCanvas })), {
  ssr: false,
  loading: () => <div className="h-full w-full bg-slate-900" />
});

const AudioCanvas = nextDynamic(() => import('./components/audio-canvas').then(m => ({ default: m.AudioCanvas })), {
  ssr: false,
  loading: () => <div className="h-full w-full bg-slate-900" />
});

const Scroll3DSection = nextDynamic(() => import('./components/scroll-3d-section').then(m => ({ default: m.Scroll3DSection })), {
  ssr: false,
  loading: () => <div className="h-[300vh] w-full bg-slate-950" />
});

// Lazy loaded sections for code splitting
const AttemptsSection = lazy(() => import('./sections/attempts-section'));
const OriginStorySection = lazy(() => import('./sections/origin-story-section'));
const NeuralNetworkSection = lazy(() => import('./sections/neural-network-section'));
const AudioSection = lazy(() => import('./sections/audio-section'));
const FeaturesSection = lazy(() => import('./sections/features-section'));
const CTASection = lazy(() => import('./sections/cta-section'));
const WorldSection = lazy(() => import('./sections/world-section'));
const CompetitorComparison = lazy(() => import('./sections/competitor-comparison'));
const BenchmarkDashboard = lazy(() => import('./sections/benchmark-dashboard'));

// Skeleton loading component
const SectionSkeleton = () => (
  <div className="h-96 w-full bg-slate-900/50 animate-pulse rounded-lg" />
);

function LoadingFallback() {
  return (
    <div className="h-full w-full flex items-center justify-center bg-slate-900">
      <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500" />
    </div>
  );
}

function HomePageContent() {
  const [isRouteDialog, setIsRouteDialog] = useState(false);
  const [showDownload, setShowDownload] = useState(false);

  return (
    <>
      <main id="main-content" tabIndex={-1} className="bg-slate-950 dark:bg-slate-950 bg-white text-white dark:text-white text-gray-900 overflow-x-hidden relative">
        <FloatingOrbs />

        {/* Hero Section with Video Background */}
        <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
          <Suspense fallback={<div className="absolute inset-0 bg-slate-950" />}>
            <HeroVideoBackground />
          </Suspense>

          <div className="relative z-10 text-center px-4 max-w-5xl mx-auto">

            <p className="text-xl md:text-2xl text-slate-300 mb-8 max-w-3xl mx-auto">
              <TypewriterEffect
                text="AI Voice Agent running on your GPU. 0.73s latency. 209 tests passing. Zero API costs."
                speed={30}
                delay={500}
              />
            </p>

            <ApiStatus />

            <div className="flex flex-wrap justify-center gap-4">
              <div onClick={() => setIsRouteDialog(true)} className="cursor-pointer inline-block">
                <GradientButton
                  icon={<Mic className="w-5 h-5" />}
                  className="group"
                >
                  <MagneticButton2 className="flex items-center gap-2">
                    Try Voice Demo
                    <span className="text-xs bg-white/20 px-2 py-0.5 rounded-full group-hover:bg-white/30 transition-colors">
                      0.73s
                    </span>
                  </MagneticButton2>
                </GradientButton>
              </div>
              <GradientButton
                variant="secondary"
                href="#features"
                icon={<ArrowRight className="w-5 h-5" />}
              >
                Explore Features
              </GradientButton>
            </div>

            <div className="mt-12 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-2xl mx-auto">
              <FloatingElement delay={0}>
                <GlassCard className="p-4 text-center">
                  <div className="text-3xl font-bold text-blue-400 mb-1">0.73s</div>
                  <div className="text-xs text-slate-400">Latency</div>
                </GlassCard>
              </FloatingElement>
              <FloatingElement delay={0.1}>
                <GlassCard className="p-4 text-center">
                  <div className="text-3xl font-bold text-green-400 mb-1">209</div>
                  <div className="text-xs text-slate-400">Tests Passing</div>
                </GlassCard>
              </FloatingElement>
              <FloatingElement delay={0.2}>
                <GlassCard className="p-4 text-center">
                  <div className="text-3xl font-bold text-purple-400 mb-1">∞</div>
                  <div className="text-xs text-slate-400">Free Usage</div>
                </GlassCard>
              </FloatingElement>
              <FloatingElement delay={0.3}>
                <GlassCard className="p-4 text-center">
                  <div className="text-sm font-medium text-white"> $0 API Costs</div>
                  <div className="text-xs text-slate-400">Forever. Your GPU does the work.</div>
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

        {/* Origin Story Section - Lazy loaded */}
        <Suspense fallback={<SectionSkeleton />}>
          <OriginStorySection />
        </Suspense>

        {/* Attempts Section - Lazy loaded */}
        <Suspense fallback={<SectionSkeleton />}>
          <AttemptsSection />
        </Suspense>

        {/* Stats Section - Eager loaded (small component) */}
        <VoiceForgeStats />

        {/* Tech Stack Marquee - Eager loaded */}
        <TechStackSection />

        {/* Spline Hero - Dynamic import with SSR disabled */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<div className="h-screen w-full bg-slate-950" />}>
            <SplineHero />
          </Suspense>
        </ErrorBoundary>

        {/* Neural Network Section - Lazy loaded with canvas */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<SectionSkeleton />}>
            <NeuralNetworkSection />
          </Suspense>
        </ErrorBoundary>

        {/* Audio Visualization Section - Lazy loaded with canvas */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<SectionSkeleton />}>
            <AudioSection />
          </Suspense>
        </ErrorBoundary>

        {/* 3D Navigation Section - Lazy loaded with heavy 3D component */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<SectionSkeleton />}>
            <WorldSection />
          </Suspense>
        </ErrorBoundary>

        {/* Features Grid - Lazy loaded */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<SectionSkeleton />}>
            <FeaturesSection />
          </Suspense>
        </ErrorBoundary>

        {/* Competitor Comparison - Lazy loaded */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<SectionSkeleton />}>
            <CompetitorComparison />
          </Suspense>
        </ErrorBoundary>

        {/* Live Benchmark Dashboard - Lazy loaded */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<SectionSkeleton />}>
            <BenchmarkDashboard />
          </Suspense>
        </ErrorBoundary>

        {/* CTA Section - Lazy loaded */}
        <ErrorBoundary fallback={<HeavyFallback />}>
          <Suspense fallback={<SectionSkeleton />}>
            <CTASection />
          </Suspense>
        </ErrorBoundary>

        {/* Footer */}
        <footer className="py-12 px-4 border-t border-slate-800 dark:border-slate-800 border-gray-200 bg-slate-950 dark:bg-slate-950 bg-white relative z-10">
          <div className="max-w-6xl mx-auto">
            <div className="text-center mb-6">
              <p className="text-slate-300 dark:text-slate-300 text-gray-700 mb-4">I built this in public. Join me.</p>
              <div className="flex justify-center gap-4 mb-6">
                <GradientButton href="https://github.com/Chandranshukumar01/VoiceForge" variant="secondary" size="sm" icon={<Github className="w-4 h-4" />}>
                  ⭐ Star on GitHub
                </GradientButton>
                <GradientButton
                  href="https://twitter.com/voiceforge"
                  variant="secondary"
                  size="sm"
                >
                  🐦 Follow Updates
                </GradientButton>
                <GradientButton
                  href="https://discord.gg/voiceforge"
                  variant="secondary"
                  size="sm"
                >
                  💬 Join Discord
                </GradientButton>
              </div>
            </div>
            <div className="flex flex-col md:flex-row justify-between items-center gap-4 text-slate-500 dark:text-slate-500 text-gray-600 text-sm">
              <div>
                MIT License • 209 Tests Passing • Built with ❤️ + ☕
              </div>
              <div>
                © 2026 VoiceForge Contributors
              </div>
            </div>
          </div>
        </footer>
        <RouteChooserDialog isOpen={isRouteDialog} onClose={() => setIsRouteDialog(false)} />
        {showDownload && (
          <div className="fixed inset-0 z-[110] flex items-center justify-center p-4 bg-slate-950/50 backdrop-blur-sm" onClick={() => setShowDownload(false)}>
            <div onClick={e => e.stopPropagation()}>
              <ModelDownloadManager onComplete={() => setShowDownload(false)} />
            </div>
          </div>
        )}
      </main>
    </>
  );
}

export default function HomePage() {
  return (
    <HomePageContent />
  );
}
