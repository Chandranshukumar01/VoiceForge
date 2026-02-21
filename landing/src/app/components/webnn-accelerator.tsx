'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Cpu, Zap, Globe } from 'lucide-react';

type AccelerationType = 'webnn' | 'webgpu' | 'webgl' | 'cpu';

interface WebNNStatus {
  supported: boolean;
  deviceType: string | null;
  accelerationType: AccelerationType;
}

export function WebNNAccelerator() {
  const [status, setStatus] = useState<WebNNStatus>({
    supported: false,
    deviceType: null,
    accelerationType: 'cpu',
  });
  const [showBadge, setShowBadge] = useState(true);

  useEffect(() => {
    const detectAcceleration = async () => {
      // Check WebNN API (Chrome 131+ experimental)
      if ('ml' in navigator) {
        try {
          const ml = (navigator as any).ml;
          const context = await ml.createContext({
            devicePreference: 'gpu',
          });
          
          if (context) {
            setStatus({
              supported: true,
              deviceType: 'NPU',
              accelerationType: 'webnn',
            });
            return;
          }
        } catch {
          // WebNN not available, fallback to next
        }
      }

      // Check WebGPU
      if ('gpu' in navigator) {
        try {
          const adapter = await (navigator as any).gpu.requestAdapter();
          if (adapter) {
            setStatus({
              supported: true,
              deviceType: 'GPU',
              accelerationType: 'webgpu',
            });
            return;
          }
        } catch {
          // WebGPU not available
        }
      }

      // Check WebGL
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
      if (gl) {
        setStatus({
          supported: true,
          deviceType: 'GPU',
          accelerationType: 'webgl',
        });
        return;
      }

      // CPU fallback
      setStatus({
        supported: false,
        deviceType: null,
        accelerationType: 'cpu',
      });
    };

    detectAcceleration();
  }, []);

  if (!showBadge) {
    return (
      <button
        onClick={() => setShowBadge(true)}
        className="fixed top-4 left-4 z-40 w-8 h-8 bg-slate-900/80 backdrop-blur border border-slate-700 rounded-full flex items-center justify-center hover:bg-slate-800 transition-colors"
        title="Show Acceleration Status"
      >
        <Cpu className="w-4 h-4 text-slate-400" />
      </button>
    );
  }

  const getIcon = () => {
    switch (status.accelerationType) {
      case 'webnn':
        return <Zap className="w-4 h-4 text-yellow-400" />;
      case 'webgpu':
        return <Cpu className="w-4 h-4 text-blue-400" />;
      case 'webgl':
        return <Globe className="w-4 h-4 text-green-400" />;
      default:
        return <Cpu className="w-4 h-4 text-slate-400" />;
    }
  };

  const getLabel = () => {
    switch (status.accelerationType) {
      case 'webnn':
        return 'NPU Accelerated';
      case 'webgpu':
        return 'GPU Accelerated';
      case 'webgl':
        return 'WebGL Fallback';
      default:
        return 'CPU Mode';
    }
  };

  const getColor = () => {
    switch (status.accelerationType) {
      case 'webnn':
        return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30';
      case 'webgpu':
        return 'bg-blue-500/20 text-blue-400 border-blue-500/30';
      case 'webgl':
        return 'bg-green-500/20 text-green-400 border-green-500/30';
      default:
        return 'bg-slate-700/50 text-slate-400 border-slate-600';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="fixed top-4 left-4 z-40"
    >
      <div className={`flex items-center gap-2 px-3 py-2 rounded-lg border backdrop-blur-sm ${getColor()}`}>
        {getIcon()}
        <span className="text-xs font-medium">{getLabel()}</span>
        <button
          onClick={() => setShowBadge(false)}
          className="ml-1 opacity-60 hover:opacity-100"
        >
          ×
        </button>
      </div>
    </motion.div>
  );
}

export default WebNNAccelerator;
