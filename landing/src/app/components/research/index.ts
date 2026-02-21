/**
 * Research Components Index
 * 
 * Central export for all research-grade components.
 * These components demonstrate advanced technical capabilities
 * and are marked with "Labs" badges for experimental features.
 */

// Priority 0: Research Components
export { TransformerInterpretability } from './transformer-interpretability';
export { DistributedTracing, useTracer, tracer } from './distributed-tracing';
export { BayesianVoiceModel } from './bayesian-voice-model';

// Priority 1: Systems Architecture
export { ChaosEngineeringPanel } from './chaos-engineering-panel';
export { StreamingAnalyticsEngine } from './streaming-analytics-engine';

// Re-export types from components
export type { 
  AttentionData, 
  LogitLensData, 
  InterpretabilityProps 
} from './transformer-interpretability';

export type { 
  TraceSpan, 
  DistributedTracingProps 
} from './distributed-tracing';

export type { 
  BayesianPrediction, 
  BayesianVoiceModelProps 
} from './bayesian-voice-model';
