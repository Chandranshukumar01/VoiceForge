'use client';

import { SectionHeader } from '../components/animated-header';
import { GlassCard } from '../components/floating-elements';
import dynamic from 'next/dynamic';

import { VoiceForgeWorld as VoiceForgeWorldType } from '../components/voiceforge-world';

const VoiceForgeWorld = dynamic(() => import('../components/voiceforge-world/default-export'), {
  ssr: false,
  loading: () => <div className="h-full w-full bg-slate-900 animate-pulse" />
});

export default function WorldSection() {
  return (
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
  );
}
