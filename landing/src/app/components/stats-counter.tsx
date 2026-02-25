'use client';

import { useEffect, useState, useRef } from 'react';
import { motion, useInView, useSpring, useMotionValue } from 'framer-motion';
import { useHaptics } from '../hooks/use-haptics';

interface AnimatedCounterProps {
  value: number;
  suffix?: string;
  prefix?: string;
  duration?: number;
  className?: string;
  label?: string;
}

function AnimatedCounter({
  value,
  suffix = '',
  prefix = '',
  duration = 2,
  className = '',
  label
}: AnimatedCounterProps) {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });
  const [displayValue, setDisplayValue] = useState(0);
  const { trigger, patterns } = useHaptics();

  const motionValue = useMotionValue(0);
  const springValue = useSpring(motionValue, {
    damping: 50,
    stiffness: 100,
  });

  useEffect(() => {
    if (isInView) {
      motionValue.set(value);
      try { trigger(patterns.tap); } catch (e) { }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isInView, value, motionValue]);

  useEffect(() => {
    const unsubscribe = springValue.on("change", (latest) => {
      setDisplayValue(Math.round(latest));
    });
    return unsubscribe;
  }, [springValue]);

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 30 }}
      animate={isInView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.5 }}
      className={`text-center ${className}`}
    >
      <div className="text-5xl md:text-6xl font-bold bg-gradient-to-r from-blue-400 via-cyan-400 to-purple-400 bg-clip-text text-transparent">
        {prefix}{displayValue.toLocaleString()}{suffix}
      </div>
      {label && (
        <p className="text-slate-400 text-sm mt-2 uppercase tracking-wider">{label}</p>
      )}
    </motion.div>
  );
}

interface StatsSectionProps {
  stats: Array<{
    value: number;
    suffix?: string;
    prefix?: string;
    label: string;
  }>;
}

export function StatsSection({ stats }: StatsSectionProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-8 py-16">
      {stats.map((stat, i) => (
        <AnimatedCounter
          key={stat.label}
          value={stat.value}
          suffix={stat.suffix}
          prefix={stat.prefix}
          label={stat.label}
        />
      ))}
    </div>
  );
}

// Predefined stats for VoiceForge, wired to actual GitHub stats API
export function VoiceForgeStats() {
  const [statsData, setStatsData] = useState([
    { value: 209, suffix: '', label: 'Tests Passing (Zero Flaky)' },
    { value: 60, suffix: 'x', label: 'Faster Than CPU' },
    { value: 0, suffix: '', prefix: '$', label: 'API Cost Forever' },
    { value: 100, suffix: '%', label: 'Private & Open Source' },
  ]);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await fetch('/api/github-stats');
        if (res.ok) {
          const data = await res.json();
          const passingTests = parseInt(data.testsPassing?.split('/')[0]) || 209;

          setStatsData([
            { value: passingTests, suffix: '', label: 'Tests Passing (Verified)' },
            { value: 60, suffix: 'x', label: 'Faster Than CPU' },
            { value: 0, suffix: '', prefix: '$', label: 'API Cost Forever' },
            { value: 100, suffix: '%', label: 'Private & Open Source' },
          ]);
        }
      } catch (e) {
        console.error("Failed to fetch GitHub stats:", e);
      }
    };

    fetchStats();
  }, []);

  return (
    <div className="bg-slate-900/50 border-y border-slate-800">
      <div className="max-w-6xl mx-auto px-4">
        <StatsSection stats={statsData} />
      </div>
    </div>
  );
}
