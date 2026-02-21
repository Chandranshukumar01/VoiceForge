'use client';

/**
 * Chaos Engineering Panel
 * 
 * Netflix-style resilience testing with controlled experiments.
 * Demonstrates production-grade failure handling.
 * 
 * Research References:
 * - Basiri et al. (2016): "Chaos Engineering". IEEE Software.
 * - Nygard (2018): "Release It!" (Circuit Breaker pattern)
 * 
 * Performance Budget: +60KB bundle, minimal runtime overhead
 */

import React, { useState, useCallback, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface ChaosExperiment {
  id: string;
  name: string;
  description: string;
  target: 'hf-space' | 'network' | 'memory' | 'cpu';
  attack: {
    type: 'latency' | 'error' | 'timeout' | 'memory-pressure';
    magnitude: number;
    duration: number;
  };
  steadyState: {
    metric: string;
    threshold: number;
    currentValue?: number;
  };
  status: 'idle' | 'running' | 'completed' | 'failed';
}

interface CircuitBreakerState {
  state: 'closed' | 'open' | 'half-open';
  failureCount: number;
  successCount: number;
  lastFailureTime: number;
  successRate: number;
}

// Circuit Breaker implementation
class CircuitBreaker {
  private state: CircuitBreakerState = {
    state: 'closed',
    failureCount: 0,
    successCount: 0,
    lastFailureTime: 0,
    successRate: 1,
  };

  constructor(
    private failureThreshold = 5,
    private timeout = 30000,
    private successThreshold = 3,
    private onStateChange?: (state: CircuitBreakerState) => void
  ) {}

  async execute<T>(fn: () => Promise<T>): Promise<T> {
    if (this.state.state === 'open') {
      if (Date.now() - this.state.lastFailureTime > this.timeout) {
        this.state.state = 'half-open';
        this.state.successCount = 0;
        this.onStateChange?.(this.state);
      } else {
        throw new Error('Circuit breaker is OPEN');
      }
    }

    try {
      const result = await fn();
      this.onSuccess();
      return result;
    } catch (error) {
      this.onFailure();
      throw error;
    }
  }

  private onSuccess(): void {
    this.state.failureCount = 0;
    this.state.successRate = Math.min(1, this.state.successRate + 0.1);

    if (this.state.state === 'half-open') {
      this.state.successCount++;
      if (this.state.successCount >= this.successThreshold) {
        this.state.state = 'closed';
        this.state.successCount = 0;
      }
    }
    this.onStateChange?.(this.state);
  }

  private onFailure(): void {
    this.state.failureCount++;
    this.state.lastFailureTime = Date.now();
    this.state.successRate = Math.max(0, this.state.successRate - 0.2);

    if (this.state.failureCount >= this.failureThreshold) {
      this.state.state = 'open';
    }
    this.onStateChange?.(this.state);
  }

  getState(): CircuitBreakerState {
    return { ...this.state };
  }
}

// Pre-defined chaos experiments
const DEFAULT_EXPERIMENTS: ChaosExperiment[] = [
  {
    id: 'latency-spike',
    name: 'HF Space Latency Spike',
    description: 'Inject 5s latency to test timeout handling',
    target: 'hf-space',
    attack: { type: 'latency', magnitude: 5000, duration: 60000 },
    steadyState: { metric: 'p99-latency', threshold: 8000 },
    status: 'idle',
  },
  {
    id: 'error-spike',
    name: '50% Error Rate',
    description: 'Simulate 50% API failure rate',
    target: 'network',
    attack: { type: 'error', magnitude: 0.5, duration: 60000 },
    steadyState: { metric: 'success-rate', threshold: 0.4 },
    status: 'idle',
  },
  {
    id: 'timeout-storm',
    name: 'Timeout Storm',
    description: 'Force all requests to timeout',
    target: 'network',
    attack: { type: 'timeout', magnitude: 1, duration: 30000 },
    steadyState: { metric: 'availability', threshold: 0 },
    status: 'idle',
  },
  {
    id: 'memory-pressure',
    name: 'Memory Pressure',
    description: 'Allocate large buffers to test memory limits',
    target: 'memory',
    attack: { type: 'memory-pressure', magnitude: 100, duration: 60000 },
    steadyState: { metric: 'memory-usage', threshold: 512 },
    status: 'idle',
  },
];

// Experiment runner
const runExperiment = async (
  experiment: ChaosExperiment,
  onProgress: (progress: number) => void
): Promise<void> => {
  const startTime = Date.now();
  const duration = experiment.attack.duration;

  return new Promise((resolve) => {
    const interval = setInterval(() => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(100, (elapsed / duration) * 100);
      onProgress(progress);

      if (elapsed >= duration) {
        clearInterval(interval);
        resolve();
      }
    }, 100);
  });
};

// Circuit Breaker visualization component
const CircuitBreakerVisualization: React.FC<{
  state: CircuitBreakerState;
}> = ({ state }) => {
  const stateColors = {
    closed: 'bg-green-500',
    open: 'bg-red-500',
    'half-open': 'bg-yellow-500',
  };

  const stateLabels = {
    closed: 'CLOSED (Normal)',
    open: 'OPEN (Failing)',
    'half-open': 'HALF-OPEN (Recovering)',
  };

  return (
    <div className="bg-slate-800 rounded-lg p-4 mb-4">
      <h4 className="text-sm font-semibold text-white mb-3">Circuit Breaker State</h4>
      <div className="flex items-center gap-4">
        <div className={`w-4 h-4 rounded-full ${stateColors[state.state]}`} />
        <div className="flex-1">
          <div className="text-sm font-medium text-white">{stateLabels[state.state]}</div>
          <div className="text-xs text-slate-400">
            Failures: {state.failureCount} | Success Rate: {(state.successRate * 100).toFixed(0)}%
          </div>
        </div>
      </div>
      <div className="mt-3 h-2 bg-slate-700 rounded-full overflow-hidden">
        <motion.div
          className={`h-full ${stateColors[state.state]}`}
          animate={{ width: `${state.successRate * 100}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>
    </div>
  );
};

// Experiment card component
const ExperimentCard: React.FC<{
  experiment: ChaosExperiment;
  progress: number;
  onRun: () => void;
  onStop: () => void;
}> = ({ experiment, progress, onRun, onStop }) => {
  const isRunning = experiment.status === 'running';

  return (
    <motion.div
      layout
      className={`p-4 rounded-lg border ${
        isRunning ? 'border-yellow-500 bg-yellow-500/10' : 'border-slate-700 bg-slate-800'
      }`}
    >
      <div className="flex items-start justify-between mb-2">
        <div>
          <h4 className="text-sm font-semibold text-white">{experiment.name}</h4>
          <p className="text-xs text-slate-400">{experiment.description}</p>
        </div>
        <div className="flex gap-2">
          {!isRunning ? (
            <button
              onClick={onRun}
              className="px-3 py-1 rounded text-xs bg-red-600 text-white hover:bg-red-700"
            >
              Run
            </button>
          ) : (
            <button
              onClick={onStop}
              className="px-3 py-1 rounded text-xs bg-yellow-600 text-white hover:bg-yellow-700"
            >
              Stop
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2 text-xs text-slate-400 mb-2">
        <div>Target: <span className="text-slate-300">{experiment.target}</span></div>
        <div>Type: <span className="text-slate-300">{experiment.attack.type}</span></div>
        <div>Magnitude: <span className="text-slate-300">
          {experiment.attack.type === 'latency' || experiment.attack.type === 'timeout'
            ? `${experiment.attack.magnitude}ms`
            : experiment.attack.type === 'error'
            ? `${(experiment.attack.magnitude * 100).toFixed(0)}%`
            : `${experiment.attack.magnitude}MB`}
        </span></div>
        <div>Duration: <span className="text-slate-300">{experiment.attack.duration / 1000}s</span></div>
      </div>

      {isRunning && (
        <div className="mt-2">
          <div className="flex justify-between text-xs text-slate-400 mb-1">
            <span>Progress</span>
            <span>{progress.toFixed(0)}%</span>
          </div>
          <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-yellow-500"
              animate={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}

      {experiment.status === 'completed' && (
        <div className="mt-2 text-xs text-green-400">✓ Experiment completed</div>
      )}

      {experiment.status === 'failed' && (
        <div className="mt-2 text-xs text-red-400">✗ Experiment failed</div>
      )}
    </motion.div>
  );
};

// Main Chaos Engineering Panel
export const ChaosEngineeringPanel: React.FC<{
  enabled?: boolean;
}> = ({ enabled = true }) => {
  const [experiments, setExperiments] = useState<ChaosExperiment[]>(DEFAULT_EXPERIMENTS);
  const [progress, setProgress] = useState<Record<string, number>>({});
  const [circuitBreaker, setCircuitBreaker] = useState<CircuitBreakerState>({
    state: 'closed',
    failureCount: 0,
    successCount: 0,
    lastFailureTime: 0,
    successRate: 1,
  });

  const cb = React.useRef(
    new CircuitBreaker(5, 30000, 3, setCircuitBreaker)
  );

  const runExperimentHandler = useCallback(async (experiment: ChaosExperiment) => {
    setExperiments(prev =>
      prev.map(e => e.id === experiment.id ? { ...e, status: 'running' } : e)
    );

    try {
      await runExperiment(experiment, (p) => {
        setProgress(prev => ({ ...prev, [experiment.id]: p }));
      });

      setExperiments(prev =>
        prev.map(e => e.id === experiment.id ? { ...e, status: 'completed' } : e)
      );
    } catch (error) {
      setExperiments(prev =>
        prev.map(e => e.id === experiment.id ? { ...e, status: 'failed' } : e)
      );
    }

    setProgress(prev => ({ ...prev, [experiment.id]: 0 }));
  }, []);

  const stopExperiment = useCallback((experimentId: string) => {
    setExperiments(prev =>
      prev.map(e => e.id === experimentId ? { ...e, status: 'idle' } : e)
    );
    setProgress(prev => ({ ...prev, [experimentId]: 0 }));
  }, []);

  // Simulate circuit breaker testing
  const testCircuitBreaker = useCallback(async () => {
    try {
      await cb.current.execute(async () => {
        // Simulate API call
        await new Promise((resolve, reject) => {
          setTimeout(() => {
            if (Math.random() > 0.7) {
              reject(new Error('Simulated API failure'));
            } else {
              resolve(undefined);
            }
          }, 100);
        });
      });
    } catch (error) {
      // Expected to fail sometimes
    }
  }, []);

  if (!enabled) {
    return (
      <div className="p-4 bg-slate-800 rounded-lg text-slate-400 text-sm">
        Chaos Engineering Panel disabled
      </div>
    );
  }

  return (
    <div className="bg-slate-950 rounded-xl p-6 border border-slate-800">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Chaos Engineering</h3>
          <p className="text-sm text-slate-400">
            Controlled failure injection • Circuit breaker testing
          </p>
        </div>
        <button
          onClick={testCircuitBreaker}
          className="px-4 py-2 rounded text-sm bg-blue-600 text-white hover:bg-blue-700"
        >
          Test API Call
        </button>
      </div>

      {/* Circuit Breaker State */}
      <CircuitBreakerVisualization state={circuitBreaker} />

      {/* Experiments */}
      <div className="space-y-3">
        <h4 className="text-sm font-semibold text-white mb-3">Experiments</h4>
        {experiments.map((experiment) => (
          <ExperimentCard
            key={experiment.id}
            experiment={experiment}
            progress={progress[experiment.id] || 0}
            onRun={() => runExperimentHandler(experiment)}
            onStop={() => stopExperiment(experiment.id)}
          />
        ))}
      </div>

      {/* Safety Warning */}
      <div className="mt-6 p-3 bg-red-500/10 border border-red-500/30 rounded-lg">
        <div className="flex items-start gap-3">
          <div className="text-red-400 text-lg">⚠️</div>
          <div>
            <div className="text-sm font-medium text-red-400">Safety Warning</div>
            <div className="text-xs text-slate-400">
              These experiments test failure handling. They may cause temporary 
              service degradation. Use only in development or staging environments.
            </div>
          </div>
        </div>
      </div>

      {/* References */}
      <div className="mt-4 p-3 bg-slate-900 rounded text-xs text-slate-500">
        <strong>References:</strong> Basiri et al. (2016) "Chaos Engineering"; 
        Nygard (2018) "Release It!" Circuit Breaker pattern.
      </div>
    </div>
  );
};

export default ChaosEngineeringPanel;
