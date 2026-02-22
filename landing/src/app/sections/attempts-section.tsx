'use client';

import { FloatingElement, GlassCard } from '../components/floating-elements';
import { SectionHeader } from '../components/animated-header';
import { GlitchText } from '../components/glitch-text';

const ATTEMPTS = [
  {
    status: 'DELETED',
    name: 'Attempt 1',
    tech: 'Python backend + React frontend',
    latency: '2.3s',
    latencyColor: 'text-red-400',
    problem: 'Network round-trip',
    deletedDate: 'March 2025',
    icon: '❌',
  },
  {
    status: 'DELETED',
    name: 'Attempt 2',
    tech: 'WebAssembly with Rust',
    latency: '1.1s',
    latencyColor: 'text-yellow-400',
    problem: '50MB bundle',
    deletedDate: 'May 2025',
    icon: '❌',
  },
  {
    status: 'DELETED',
    name: 'Attempt 3',
    tech: 'WebLLM in-browser',
    latency: '0.89s',
    latencyColor: 'text-yellow-400',
    problem: '2.2GB download',
    deletedDate: 'February 2026',
    icon: '❌',
  },
  {
    status: '✓ THIS',
    name: 'Attempt 4',
    tech: 'WebGPU + HF Space hybrid',
    latency: '0.73s ✓',
    latencyColor: 'text-green-400 font-bold',
    bundle: '500KB ✓',
    load: '<3s ✓',
    isSuccess: true,
    icon: '✅',
  },
];

export function AttemptsSection() {
  return (
    <section className="py-24 px-4 bg-slate-950 relative">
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
          {ATTEMPTS.map((attempt, i) => (
            <FloatingElement key={attempt.name} delay={i * 0.1}>
              <GlassCard className={`h-full ${attempt.isSuccess ? 'border-green-500/30' : 'opacity-60'}`}>
                <div className={`absolute top-4 right-4 ${attempt.isSuccess ? 'bg-green-500/20 text-green-400 font-bold' : 'bg-red-500/20 text-red-400'} text-xs px-2 py-1 rounded`}>
                  {attempt.status}
                </div>
                <div className={`w-12 h-12 rounded-xl ${attempt.isSuccess ? 'bg-green-500/20' : 'bg-red-500/20'} flex items-center justify-center mb-4`}>
                  <span className="text-2xl">{attempt.icon}</span>
                </div>
                <h3 className={`text-lg font-semibold mb-2 ${attempt.isSuccess ? 'text-white' : 'text-slate-400'}`}>{attempt.name}</h3>
                <p className={`text-sm mb-3 ${attempt.isSuccess ? 'text-slate-300' : 'text-slate-500'}`}>{attempt.tech}</p>
                <div className="space-y-2 text-xs text-slate-600">
                  <div className="flex justify-between">
                    <span>Latency:</span>
                    <span className={attempt.latencyColor}>{attempt.latency}</span>
                  </div>
                  {attempt.bundle && (
                    <div className="flex justify-between">
                      <span>Bundle:</span>
                      <span className="text-green-400">{attempt.bundle}</span>
                    </div>
                  )}
                  {attempt.load && (
                    <div className="flex justify-between">
                      <span>Load:</span>
                      <span className="text-green-400">{attempt.load}</span>
                    </div>
                  )}
                  {attempt.problem && (
                    <div className="flex justify-between">
                      <span>Problem:</span>
                      <span>{attempt.problem}</span>
                    </div>
                  )}
                </div>
                {attempt.deletedDate ? (
                  <p className="text-xs text-slate-600 mt-3 pt-3 border-t border-slate-800">Deleted: {attempt.deletedDate}</p>
                ) : (
                  <p className="text-xs text-green-400/70 mt-3 pt-3 border-t border-green-500/20">This is VoiceForge</p>
                )}
              </GlassCard>
            </FloatingElement>
          ))}
        </div>
      </div>
    </section>
  );
}

export default AttemptsSection;
