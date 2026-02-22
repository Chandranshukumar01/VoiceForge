'use client';

import { Suspense } from 'react';
import { SectionHeader } from '../components/animated-header';
import { GlassCard } from '../components/floating-elements';
import { LoadingFallback } from '../components/loading-fallback';
import dynamic from 'next/dynamic';

// Lazy loaded canvas components
const NeuralNetworkCanvas = dynamic(() => import('../components/neural-canvas').then(m => ({ default: m.NeuralNetworkCanvas })), {
  ssr: false,
  loading: () => <LoadingFallback />
});

export default function NeuralNetworkSection() {
  return (
    <section className="py-24 px-4 min-h-screen relative">
      <div className="max-w-6xl mx-auto relative z-10">
        <SectionHeader
          title="See the AI Think"
          subtitle="As you speak, watch your voice travel through 5 layers of artificial neurons."
        />
        
        <div className="flex justify-center mb-8">
          <svg className="w-64 h-32 opacity-50" viewBox="0 0 64 32">
            <NeuralNetworkSVG />
          </svg>
        </div>
        
        <GlassCard className="h-[600px]">
          <Suspense fallback={<LoadingFallback />}>
            <NeuralNetworkCanvas />
          </Suspense>
        </GlassCard>
      </div>
    </section>
  );
}

function NeuralNetworkSVG() {
  return (
    <g fill="currentColor" className="text-blue-500">
      {/* Input layer */}
      {[...Array(3)].map((_, i) => (
        <circle key={`input-${i}`} cx="4" cy={(i + 1) * 8} r="2" opacity={0.3} />
      ))}
      
      {/* Hidden layers */}
      {[...Array(4)].map((_, layer) => (
        [...Array(5)].map((_, node) => (
          <circle 
            key={`hidden-${layer}-${node}`}
            cx={(layer + 1) * 12 + 8}
            cy={(node + 0.5) * 5.5}
            r="2"
            opacity={0.5}
          />
        ))
      ))}
      
      {/* Output layer */}
      {[...Array(2)].map((_, i) => (
        <circle key={`output-${i}`} cx="60" cy={(i + 1.5) * 10} r="2" opacity={0.3} />
      ))}
    </g>
  );
}
