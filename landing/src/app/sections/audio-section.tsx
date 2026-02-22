'use client';

import { Suspense } from 'react';
import { SectionHeader } from '../components/animated-header';
import { GlassCard } from '../components/floating-elements';
import { SoundWave, CircularSoundWave, AudioVisualizer } from '../components/sound-wave';
import { LoadingFallback } from '../components/loading-fallback';
import dynamic from 'next/dynamic';

const AudioCanvas = dynamic(() => import('../components/audio-canvas').then(m => m.default || m.AudioCanvas || m), {
  ssr: false,
  loading: () => <LoadingFallback />
});

export default function AudioSection() {
  return (
    <section className="py-24 px-4 bg-slate-900 relative">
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
  );
}
