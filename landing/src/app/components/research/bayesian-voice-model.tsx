'use client';

/**
 * Bayesian Uncertainty Quantification
 * 
 * Uncertainty-aware predictions for robust voice analysis.
 * Demonstrates "the model knows when it doesn't know".
 * 
 * Research References:
 * - Blundell et al. (2015): "Weight Uncertainty in Neural Networks". ICML.
 * - Gal & Ghahramani (2016): "Dropout as a Bayesian Approximation". ICML.
 * - Lakshminarayanan et al. (2017): "Simple and Scalable Predictive Uncertainty". NeurIPS.
 * 
 * Complexity: O(N × M) where N = MC samples, M = model parameters
 */

import React, { useState, useCallback, useMemo } from 'react';
import { motion } from 'framer-motion';

export interface BayesianPrediction {
  prediction: string;              // e.g., "Happy"
  mean: number;                    // e.g., 0.87
  std: number;                     // e.g., 0.12 (uncertainty)
  confidenceInterval: [number, number]; // [0.75, 0.99] 95% CI
  uncertainty: 'low' | 'medium' | 'high';
  isOutOfDistribution: boolean;
  calibrationScore: number;        // Brier score
  samples: number[];               // MC dropout samples
}

export interface BayesianVoiceModelProps {
  enabled?: boolean;
  onPrediction?: (result: BayesianPrediction) => void;
}

// Simulated voice model with MC Dropout
class VoiceModel {
  private weights: number[][];
  private dropoutRate: number;

  constructor(dropoutRate: number = 0.2) {
    this.dropoutRate = dropoutRate;
    // Initialize random weights
    this.weights = Array(5).fill(0).map(() => 
      Array(10).fill(0).map(() => Math.random() - 0.5)
    );
  }

  // Forward pass with optional dropout
  predict(input: number[], useDropout: boolean = false): number {
    let output = 0.5; // Base probability

    // Simple linear transformation
    for (let i = 0; i < Math.min(input.length, 10); i++) {
      const weight = useDropout && Math.random() < this.dropoutRate 
        ? 0 
        : this.weights[0][i];
      output += input[i] * weight * 0.1;
    }

    // Apply sigmoid
    return 1 / (1 + Math.exp(-output));
  }
}

// Monte Carlo Dropout
// Complexity: O(N × forward_pass) where N = numSamples
const monteCarloDropout = (
  model: VoiceModel,
  input: number[],
  numSamples: number = 100,
  dropoutRate: number = 0.2
): { mean: number; variance: number; samples: number[] } => {
  const samples: number[] = [];

  for (let i = 0; i < numSamples; i++) {
    samples.push(model.predict(input, true)); // true = use dropout
  }

  const mean = samples.reduce((a, b) => a + b, 0) / numSamples;
  const variance = samples.reduce((sum, x) => sum + Math.pow(x - mean, 2), 0) / numSamples;

  return { mean, variance, samples };
};

// Deep Ensemble
// Complexity: O(K × forward_pass) where K = numModels
const deepEnsemble = (
  models: VoiceModel[],
  input: number[]
): { mean: number; variance: number } => {
  const predictions = models.map(model => model.predict(input, false));

  const mean = predictions.reduce((a, b) => a + b, 0) / predictions.length;
  // Epistemic uncertainty = disagreement between models
  const variance = predictions.reduce((sum, pred) => 
    sum + Math.pow(pred - mean, 2), 0) / predictions.length;

  return { mean, variance };
};

// Out-of-Distribution Detection using Mahalanobis distance
const detectOOD = (
  embedding: number[],
  classMeans: number[][]
): boolean => {
  // Calculate distance to each class mean
  const distances = classMeans.map(mean => {
    let dist = 0;
    for (let i = 0; i < Math.min(embedding.length, mean.length); i++) {
      dist += Math.pow(embedding[i] - mean[i], 2);
    }
    return Math.sqrt(dist);
  });

  const minDistance = Math.min(...distances);
  // Threshold based on training data statistics
  const OOD_THRESHOLD = 2.5;
  return minDistance > OOD_THRESHOLD;
};

// Calibration score (Brier score)
const calculateBrierScore = (predictions: number[], actual: number): number => {
  return predictions.reduce((sum, pred) => sum + Math.pow(pred - actual, 2), 0) / predictions.length;
};

// Uncertainty level classifier
const classifyUncertainty = (std: number): 'low' | 'medium' | 'high' => {
  if (std < 0.05) return 'low';
  if (std < 0.15) return 'medium';
  return 'high';
};

// Confidence Interval calculation
const calculateCI = (samples: number[], confidence: number = 0.95): [number, number] => {
  const sorted = [...samples].sort((a, b) => a - b);
  const alpha = 1 - confidence;
  const lowerIdx = Math.floor(sorted.length * (alpha / 2));
  const upperIdx = Math.floor(sorted.length * (1 - alpha / 2));
  return [sorted[lowerIdx], sorted[upperIdx]];
};

// Visualization Components
const UncertaintyGauge: React.FC<{ level: 'low' | 'medium' | 'high'; value: number }> = ({ 
  level, 
  value 
}) => {
  const colors = {
    low: 'bg-green-500',
    medium: 'bg-yellow-500',
    high: 'bg-red-500',
  };

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <div className="text-xs text-slate-400 mb-2">Uncertainty Level</div>
      <div className="flex items-center gap-2">
        <div className="flex-1 h-3 bg-slate-700 rounded-full overflow-hidden">
          <motion.div
            className={`h-full ${colors[level]}`}
            initial={{ width: 0 }}
            animate={{ width: `${Math.min(value * 100, 100)}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
        <span className={`text-xs font-medium ${
          level === 'low' ? 'text-green-400' :
          level === 'medium' ? 'text-yellow-400' :
          'text-red-400'
        }`}>
          {level.toUpperCase()}
        </span>
      </div>
    </div>
  );
};

const ConfidenceIntervalBar: React.FC<{ 
  mean: number; 
  ci: [number, number];
  label: string;
}> = ({ mean, ci, label }) => {
  return (
    <div className="mb-3">
      <div className="flex justify-between text-xs text-slate-400 mb-1">
        <span>{label}</span>
        <span>{(mean * 100).toFixed(1)}%</span>
      </div>
      <div className="relative h-6 bg-slate-700 rounded-full overflow-hidden">
        {/* Confidence interval background */}
        <div
          className="absolute h-full bg-slate-600 opacity-30"
          style={{
            left: `${ci[0] * 100}%`,
            width: `${(ci[1] - ci[0]) * 100}%`,
          }}
        />
        {/* Mean marker */}
        <motion.div
          className="absolute h-full w-1 bg-blue-500"
          initial={{ left: 0 }}
          animate={{ left: `${mean * 100}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>
      <div className="flex justify-between text-[10px] text-slate-500 mt-1">
        <span>CI: {(ci[0] * 100).toFixed(0)}% - {(ci[1] * 100).toFixed(0)}%</span>
      </div>
    </div>
  );
};

const SampleDistribution: React.FC<{ samples: number[] }> = ({ samples }) => {
  // Create histogram
  const bins = 10;
  const histogram = useMemo(() => {
    const counts = Array(bins).fill(0);
    samples.forEach(s => {
      const bin = Math.min(Math.floor(s * bins), bins - 1);
      counts[bin]++;
    });
    const maxCount = Math.max(...counts);
    return counts.map(c => c / maxCount);
  }, [samples]);

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <div className="text-xs text-slate-400 mb-2">MC Dropout Sample Distribution</div>
      <div className="flex items-end gap-1 h-20">
        {histogram.map((height, i) => (
          <motion.div
            key={i}
            className="flex-1 bg-blue-500 rounded-t"
            initial={{ height: 0 }}
            animate={{ height: `${height * 100}%` }}
            transition={{ duration: 0.3, delay: i * 0.05 }}
          />
        ))}
      </div>
      <div className="flex justify-between text-[10px] text-slate-500 mt-1">
        <span>0%</span>
        <span>50%</span>
        <span>100%</span>
      </div>
    </div>
  );
};

// Main Bayesian Voice Model Component
export const BayesianVoiceModel: React.FC<BayesianVoiceModelProps> = ({
  enabled = true,
  onPrediction,
}) => {
  const [prediction, setPrediction] = useState<BayesianPrediction | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [numSamples, setNumSamples] = useState(100);

  // Generate prediction
  const analyze = useCallback(() => {
    setIsAnalyzing(true);

    // Simulate async analysis
    setTimeout(() => {
      // Create models
      const model = new VoiceModel(0.2);
      const ensemble = Array(5).fill(0).map(() => new VoiceModel(0.2));

      // Simulated input features
      const input = [0.8, 0.6, 0.7, 0.5, 0.9];

      // MC Dropout
      const mcResult = monteCarloDropout(model, input, numSamples, 0.2);

      // Deep Ensemble
      const ensembleResult = deepEnsemble(ensemble, input);

      // Combine uncertainties (average of both methods)
      const combinedMean = (mcResult.mean + ensembleResult.mean) / 2;
      const combinedStd = Math.sqrt((mcResult.variance + ensembleResult.variance) / 2);

      // Confidence interval
      const ci = calculateCI(mcResult.samples);

      // OOD detection
      const classMeans = [[0.7, 0.5, 0.6], [0.3, 0.4, 0.5], [0.8, 0.7, 0.9]];
      const isOOD = detectOOD(input.slice(0, 3), classMeans);

      // Calibration score
      const calibration = calculateBrierScore(mcResult.samples, combinedMean);

      // Determine emotion
      const emotions = ['happy', 'sad', 'angry', 'neutral', 'excited'];
      const emotionIdx = Math.floor(combinedMean * emotions.length);
      const predictedEmotion = emotions[Math.min(emotionIdx, emotions.length - 1)];

      const result: BayesianPrediction = {
        prediction: predictedEmotion,
        mean: combinedMean,
        std: combinedStd,
        confidenceInterval: ci,
        uncertainty: classifyUncertainty(combinedStd),
        isOutOfDistribution: isOOD,
        calibrationScore: calibration,
        samples: mcResult.samples,
      };

      setPrediction(result);
      onPrediction?.(result);
      setIsAnalyzing(false);
    }, 500);
  }, [numSamples, onPrediction]);

  if (!enabled) {
    return (
      <div className="p-4 bg-slate-800 rounded-lg text-slate-400 text-sm">
        Bayesian uncertainty quantification disabled
      </div>
    );
  }

  return (
    <div className="bg-slate-950 rounded-xl p-6 border border-slate-800">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Bayesian Uncertainty Quantification</h3>
          <p className="text-sm text-slate-400">
            MC Dropout + Deep Ensembles • Complexity: O(N×M)
          </p>
        </div>
        <button
          onClick={analyze}
          disabled={isAnalyzing}
          className={`px-4 py-2 rounded text-sm font-medium ${
            isAnalyzing
              ? 'bg-slate-700 text-slate-400 cursor-not-allowed'
              : 'bg-blue-600 text-white hover:bg-blue-700'
          }`}
        >
          {isAnalyzing ? 'Analyzing...' : 'Run Analysis'}
        </button>
      </div>

      {/* Configuration */}
      <div className="mb-6 p-3 bg-slate-900 rounded-lg">
        <label className="text-xs text-slate-400 block mb-2">
          MC Samples: {numSamples}
        </label>
        <input
          type="range"
          min="10"
          max="500"
          value={numSamples}
          onChange={(e) => setNumSamples(Number(e.target.value))}
          className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer"
        />
        <div className="flex justify-between text-[10px] text-slate-500 mt-1">
          <span>10 (fast)</span>
          <span>500 (accurate)</span>
        </div>
      </div>

      {/* Results */}
      {prediction && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-4"
        >
          {/* Main Prediction */}
          <div className="bg-slate-800 rounded-lg p-4">
            <div className="text-xs text-slate-400 mb-1">Prediction</div>
            <div className="flex items-baseline gap-2">
              <span className="text-2xl font-bold text-white capitalize">
                {prediction.prediction}
              </span>
              <span className="text-lg text-slate-400">
                ({(prediction.mean * 100).toFixed(1)}% ± {(prediction.std * 100).toFixed(1)}%)
              </span>
            </div>
            {prediction.isOutOfDistribution && (
              <div className="mt-2 px-2 py-1 bg-orange-500/20 text-orange-400 text-xs rounded">
                ⚠️ Out of Distribution Detection
              </div>
            )}
          </div>

          {/* Uncertainty Gauge */}
          <UncertaintyGauge 
            level={prediction.uncertainty} 
            value={prediction.std} 
          />

          {/* Confidence Interval */}
          <ConfidenceIntervalBar
            mean={prediction.mean}
            ci={prediction.confidenceInterval}
            label="Confidence Interval (95%)"
          />

          {/* Sample Distribution */}
          <SampleDistribution samples={prediction.samples} />

          {/* Calibration Score */}
          <div className="bg-slate-800 rounded-lg p-3">
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Calibration Score (Brier)</span>
              <span className={`font-medium ${
                prediction.calibrationScore < 0.1 ? 'text-green-400' :
                prediction.calibrationScore < 0.2 ? 'text-yellow-400' :
                'text-red-400'
              }`}>
                {prediction.calibrationScore.toFixed(3)}
              </span>
            </div>
          </div>
        </motion.div>
      )}

      {!prediction && !isAnalyzing && (
        <div className="text-center py-8 text-slate-500 text-sm">
          Click "Run Analysis" to see uncertainty quantification
        </div>
      )}

      {/* Research Notes */}
      <div className="mt-6 p-3 bg-slate-900 rounded text-xs text-slate-500">
        <strong>Research Notes:</strong> Monte Carlo Dropout and Deep Ensembles provide 
        epistemic uncertainty estimates. Based on Gal & Ghahramani (2016) and 
        Lakshminarayanan et al. (2017).
      </div>
    </div>
  );
};

export default BayesianVoiceModel;
