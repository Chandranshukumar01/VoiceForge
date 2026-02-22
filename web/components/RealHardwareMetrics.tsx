"use client";

// components/RealHardwareMetrics.tsx
// Real-time backend hardware monitoring via WebSocket

import { useEffect, useState } from 'react';
import { motion } from "framer-motion";
import { Activity, Cpu, HardDrive, Zap, Thermometer } from "lucide-react";

interface HardwareMetrics {
  timestamp: number;
  cpu: {
    percent: number;
    frequency_mhz: number;
    cores_logical: number;
    cores_physical: number;
  };
  memory: {
    total_gb: number;
    available_gb: number;
    used_gb: number;
    percent_used: number;
  };
  gpu: {
    available: boolean;
    name?: string;
    utilization_percent?: number;
    memory_used_gb?: number;
    memory_total_gb?: number;
    temperature_c?: number;
    power_draw_w?: number;
    error?: string;
  } | null;
  disk: {
    total_gb: number;
    free_gb: number;
    used_gb: number;
    percent_used: number;
  };
}

export function RealHardwareMetrics() {
  const [metrics, setMetrics] = useState<HardwareMetrics | null>(null);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Use HTTP polling instead of WebSocket (more reliable)
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    let intervalId: ReturnType<typeof setInterval> | null = null;
    
    const fetchMetrics = async () => {
      try {
        const response = await fetch(`${apiUrl}/api/v1/hardware/status`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        setMetrics(data);
        setConnected(true);
        setError(null);
      } catch (err) {
        console.error('[Hardware] Fetch error:', err);
        setConnected(false);
        setError("Hardware monitoring unavailable");
      }
    };
    
    // Fetch immediately and then every 2 seconds
    fetchMetrics();
    intervalId = setInterval(fetchMetrics, 2000);
    
    return () => {
      if (intervalId) clearInterval(intervalId);
    };
  }, []);

  if (error) {
    return (
      <div className="glass-panel p-4 text-center">
        <div className="text-yellow-400 text-sm">{error}</div>
        <div className="text-xs text-[var(--muted-foreground)] mt-1">
          Backend hardware monitoring offline
        </div>
      </div>
    );
  }

  if (!metrics) {
    return (
      <div className="glass-panel p-4 space-y-3">
        <div className="flex items-center gap-2">
          <Activity className="w-4 h-4 text-[var(--muted-foreground)] animate-pulse" />
          <span className="text-sm font-medium">Connecting to hardware monitor...</span>
        </div>
        <div className="h-2 bg-[var(--muted)] rounded-full animate-pulse" />
      </div>
    );
  }

  const { cpu, memory, gpu } = metrics;

  return (
    <div className="glass-panel p-4 space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Activity className={`w-4 h-4 ${connected ? "text-[var(--neon-green)]" : "text-yellow-500"}`} />
          <span className="text-sm font-medium">Live Hardware Metrics</span>
        </div>
        <span className={`text-xs px-2 py-0.5 rounded ${
          connected ? 'bg-[var(--neon-green)]/20 text-[var(--neon-green)]' : 'bg-yellow-500/20 text-yellow-400'
        }`}>
          {connected ? 'LIVE' : 'RECONNECTING'}
        </span>
      </div>

      {/* CPU */}
      <div className="space-y-1">
        <div className="flex justify-between text-xs">
          <span className="text-[var(--muted-foreground)] flex items-center gap-1">
            <Cpu className="w-3 h-3" />
            CPU ({cpu.cores_logical} cores)
          </span>
          <span className="text-[var(--foreground)]">
            {cpu.frequency_mhz ? `${(cpu.frequency_mhz / 1000).toFixed(2)} GHz` : 'N/A'}
          </span>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex-1 bg-[var(--muted)] rounded-full h-2 overflow-hidden">
            <motion.div
              className={`h-full ${
                cpu.percent > 80 ? 'bg-red-500' : cpu.percent > 50 ? 'bg-yellow-500' : 'bg-[var(--neon-green)]'
              }`}
              initial={{ width: 0 }}
              animate={{ width: `${cpu.percent}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>
          <span className="text-xs w-10 text-right">{cpu.percent.toFixed(0)}%</span>
        </div>
      </div>

      {/* GPU */}
      {gpu?.available ? (
        <div className="space-y-1">
          <div className="flex justify-between text-xs">
            <span className="text-[var(--muted-foreground)] flex items-center gap-1">
              <Zap className="w-3 h-3" />
              {gpu.name}
            </span>
            <span className="text-[var(--foreground)] flex items-center gap-1">
              <Thermometer className="w-3 h-3" />
              {gpu.temperature_c}°C
            </span>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex-1 bg-[var(--muted)] rounded-full h-2 overflow-hidden">
              <motion.div
                className={`h-full ${
                  gpu.utilization_percent! > 90 ? 'bg-purple-500' : 'bg-blue-500'
                }`}
                initial={{ width: 0 }}
                animate={{ width: `${gpu.utilization_percent}%` }}
                transition={{ duration: 0.5 }}
              />
            </div>
            <span className="text-xs w-10 text-right">{gpu.utilization_percent}%</span>
          </div>
          <div className="text-xs text-[var(--muted-foreground)]">
            VRAM: {gpu.memory_used_gb?.toFixed(1)} / {gpu.memory_total_gb?.toFixed(1)} GB
          </div>
        </div>
      ) : (
        <div className="text-xs text-yellow-400">
          GPU: {gpu?.error || 'Not detected'}
        </div>
      )}

      {/* Memory */}
      <div className="space-y-1">
        <div className="flex justify-between text-xs">
          <span className="text-[var(--muted-foreground)] flex items-center gap-1">
            <HardDrive className="w-3 h-3" />
            RAM
          </span>
          <span className="text-[var(--foreground)]">
            {memory.available_gb.toFixed(1)} GB free
          </span>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex-1 bg-[var(--muted)] rounded-full h-2 overflow-hidden">
            <motion.div
              className={`h-full ${
                memory.percent_used > 85 ? 'bg-red-500' : memory.percent_used > 70 ? 'bg-yellow-500' : 'bg-[var(--neon-green)]'
              }`}
              initial={{ width: 0 }}
              animate={{ width: `${memory.percent_used}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>
          <span className="text-xs w-10 text-right">{memory.percent_used.toFixed(0)}%</span>
        </div>
        <div className="text-xs text-[var(--muted-foreground)]">
          {memory.used_gb.toFixed(1)} / {memory.total_gb.toFixed(1)} GB used
        </div>
      </div>

      {/* Performance Stats */}
      <div className="border-t border-[var(--border)] pt-3">
        <div className="text-xs text-[var(--muted-foreground)] mb-2">Transcription Performance</div>
        <div className="grid grid-cols-2 gap-2">
          <div className="bg-[var(--muted)]/30 rounded p-2 text-center">
            <div className="text-xs text-[var(--muted-foreground)]">Target Latency</div>
            <div className="text-[var(--neon-green)] font-semibold text-sm">&lt; 5 sec</div>
          </div>
          <div className="bg-[var(--muted)]/30 rounded p-2 text-center">
            <div className="text-xs text-[var(--muted-foreground)]">RTF (Real-time Factor)</div>
            <div className="text-[var(--neon-cyan)] font-semibold text-sm">~20x</div>
          </div>
        </div>
      </div>
    </div>
  );
}
