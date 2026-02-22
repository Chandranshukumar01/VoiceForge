'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { X, Activity, Globe, Clock } from 'lucide-react';

interface HFSpaceStatus {
  online: boolean;
  latency: number;
  lastChecked: Date;
}

export function LiveActivity() {
  const [status, setStatus] = useState<HFSpaceStatus>({
    online: false,
    latency: 0,
    lastChecked: new Date(),
  });
  const [isVisible, setIsVisible] = useState(true);
  const [isLoading, setIsLoading] = useState(true);

  // Check HF Space health
  useEffect(() => {
    let isMounted = true;
    
    const checkStatus = async () => {
      try {
        const start = performance.now();
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 5000);
        
        // Use no-cors mode to avoid preflight issues
        await fetch('https://lordofgaming-voiceforge-demo.hf.space/', {
          method: 'HEAD',
          mode: 'no-cors',
          signal: controller.signal,
          cache: 'no-store',
        });
        
        clearTimeout(timeoutId);
        const latency = Math.round(performance.now() - start);
        
        if (isMounted) {
          setStatus({
            online: true,
            latency,
            lastChecked: new Date(),
          });
        }
      } catch {
        if (isMounted) {
          setStatus(prev => ({
            ...prev,
            online: false,
            latency: 0,
            lastChecked: new Date(),
          }));
        }
      } finally {
        if (isMounted) setIsLoading(false);
      }
    };

    checkStatus();
    const statusInterval = setInterval(checkStatus, 30000);
    
    return () => {
      isMounted = false;
      clearInterval(statusInterval);
    };
  }, []);

  const getStatusColor = () => {
    if (!status.online) return 'bg-red-500';
    if (status.latency < 100) return 'bg-green-500';
    if (status.latency < 300) return 'bg-yellow-500';
    return 'bg-orange-500';
  };

  if (!isVisible) {
    return (
      <button
        onClick={() => setIsVisible(true)}
        className="fixed bottom-4 left-4 z-40 w-10 h-10 bg-slate-900/80 backdrop-blur border border-slate-700 rounded-full flex items-center justify-center hover:bg-slate-800 transition-colors"
        title="Show Live Activity"
      >
        <Activity className="w-4 h-4 text-slate-400" />
      </button>
    );
  }

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="fixed bottom-4 left-4 z-40"
    >
      <div className="bg-slate-900/80 backdrop-blur border border-slate-800 rounded-xl p-4 w-64 hover:bg-slate-900/90 transition-colors">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full animate-pulse ${getStatusColor()}`} />
            <span className="text-xs text-slate-400 font-medium uppercase tracking-wider">Live Status</span>
          </div>
          <button
            onClick={() => setIsVisible(false)}
            className="text-slate-500 hover:text-white transition-colors p-1 hover:bg-slate-800 rounded"
            title="Hide Live Activity"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
        
        {isLoading ? (
          <div className="text-center py-4 text-slate-500 text-sm">Checking status...</div>
        ) : (
          <div className="space-y-3">
            {/* HF Space Status */}
            <div className="flex items-center gap-3 text-sm">
              <Globe className={`w-4 h-4 ${status.online ? 'text-green-400' : 'text-red-400'}`} />
              <span className="text-slate-300 flex-1">
                HF Space
              </span>
              <span className="text-slate-500">
                {status.online ? `${status.latency}ms` : 'Offline'}
              </span>
            </div>

            {/* Connection Info */}
            <div className="flex items-center gap-3 text-sm">
              <Activity className="w-4 h-4 text-blue-400" />
              <span className="text-slate-300 flex-1">
                Backend
              </span>
              <span className="text-slate-500">
                {status.online ? 'Connected' : 'Disconnected'}
              </span>
            </div>

            {/* Last Checked */}
            <div className="flex items-center gap-3 text-sm">
              <Clock className="w-4 h-4 text-slate-400" />
              <span className="text-slate-300 flex-1">
                Last Check
              </span>
              <span className="text-slate-500">
                {status.lastChecked.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </span>
            </div>
          </div>
        )}

        <div className="mt-3 pt-3 border-t border-slate-800">
          <p className="text-xs text-slate-500 text-center">
            Connected to lordofgaming-voiceforge-demo
          </p>
        </div>
      </div>
    </motion.div>
  );
}
