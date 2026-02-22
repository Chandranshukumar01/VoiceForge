'use client';

import { FloatingElement, GlassCard } from '../components/floating-elements';
import { SectionHeader } from '../components/animated-header';
import { RevealLines, RevealChars } from '../components/reveal-text';

export function OriginStorySection() {
  return (
    <section className="py-24 px-4 bg-slate-900 relative">
      <div className="max-w-6xl mx-auto relative z-10">
        <SectionHeader
          title="Why I Built This"
          subtitle="The $86.40/month problem that started it all"
        />
        
        <div className="grid md:grid-cols-2 gap-8 items-center">
          <div className="space-y-6">
            <RevealLines 
              lines={[
                "January 2025: I needed voice AI for a project. Looked at pricing:",
                "AWS Transcribe: $0.024/minute",
                "Google Speech: $0.024/minute", 
                "Azure Speech: $0.024/minute",
                "For 10 hours of audio: $86.40/month. For a side project.",
                "My GPU sits idle 90% of the time. Why am I paying for cloud GPUs?",
                "So I built VoiceForge. It uses YOUR GPU, not theirs."
              ]}
              className="space-y-4 text-xl text-slate-300 leading-relaxed"
            />
          </div>
          
          <FloatingElement delay={0.3}>
            <GlassCard className="p-8 text-center">
              <div className="text-6xl mb-4">💸</div>
              <div className="text-4xl font-bold text-red-400 line-through mb-2">
                <RevealChars text="$86.40" delay={0.5} />
              </div>
              <div className="text-5xl font-bold text-green-400 mb-4">
                <RevealChars text="$0.00" delay={0.8} />
              </div>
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
  );
}

export default OriginStorySection;
