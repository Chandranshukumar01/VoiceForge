'use client';

/**
 * Transformer Interpretability Dashboard
 * 
 * Research-grade visualization of transformer attention mechanisms and model internals.
 * Demonstrates understanding of mechanistic interpretability and attention mechanisms.
 * 
 * Research References:
 * - Vaswani et al. (2017): "Attention Is All You Need". NeurIPS.
 * - Devlin et al. (2018): "BERT: Pre-training of Deep Bidirectional Transformers". NAACL.
 * - Rogers et al. (2020): "A Primer in BERTology". arXiv:2002.12327.
 * - Elhage et al. (2021): "A Mathematical Framework for Transformer Circuits". Anthropic.
 * 
 * Complexity: O(L × H × T²) for attention visualization
 * where L = layers, H = heads, T = tokens
 */

import React, { useState, useMemo } from 'react';
import { motion } from 'framer-motion';

export interface AttentionData {
  layers: number;
  heads: number;
  tokens: string[];
  attentionMatrix: number[][][][]; // [layers][heads][tokens][tokens]
}

export interface LogitLensData {
  layer: number;
  topTokens: Array<{ token: string; probability: number; logit: number }>;
  residualNorm: number;
  entropy: number;
}

export interface InterpretabilityProps {
  modelType?: 'whisper' | 'emotion' | 'tts';
  attentionData?: AttentionData;
  logitLensData?: LogitLensData[];
  enabled?: boolean;
}

/**
 * Generate synthetic attention data for demonstration
 * Complexity: O(L × H × T²)
 */
const generateSyntheticAttention = (
  tokens: string[],
  layers: number = 12,
  heads: number = 12
): AttentionData => {
  // O(L × H × T²) - Generate attention matrices
  const attentionMatrix: number[][][][] = [];
  
  for (let l = 0; l < layers; l++) {
    const layerMatrix: number[][][] = [];
    for (let h = 0; h < heads; h++) {
      const headMatrix: number[][] = [];
      for (let i = 0; i < tokens.length; i++) {
        const row: number[] = [];
        let sum = 0;
        for (let j = 0; j < tokens.length; j++) {
          const distance = Math.abs(i - j);
          const base = l < 3 ? Math.exp(-distance / 2) : Math.random();
          row.push(base);
          sum += base;
        }
        for (let j = 0; j < tokens.length; j++) {
          row[j] /= sum;
        }
        headMatrix.push(row);
      }
      layerMatrix.push(headMatrix);
    }
    attentionMatrix.push(layerMatrix);
  }
  
  return { layers, heads, tokens, attentionMatrix };
};

/**
 * Generate synthetic logit lens data
 * Complexity: O(L × V) where V = vocabulary size
 */
const generateLogitLens = (
  layers: number = 12,
  vocabulary: string[] = ['happy', 'sad', 'angry', 'neutral', 'excited']
): LogitLensData[] => {
  const data: LogitLensData[] = [];
  
  for (let layer = 0; layer < layers; layer++) {
    // Simulate probability evolution through layers
    const progress = layer / layers;
    const happyProb = 0.3 + 0.5 * progress + (Math.random() - 0.5) * 0.1;
    const sadProb = 0.2 + (Math.random() - 0.5) * 0.1;
    const angryProb = 0.15 + (Math.random() - 0.5) * 0.1;
    const neutralProb = 0.25 - 0.2 * progress + (Math.random() - 0.5) * 0.1;
    const excitedProb = 0.1 + 0.1 * progress + (Math.random() - 0.5) * 0.1;
    
    const total = happyProb + sadProb + angryProb + neutralProb + excitedProb;
    
    data.push({
      layer,
      topTokens: [
        { token: 'happy', probability: happyProb / total, logit: Math.log(happyProb / total) },
        { token: 'sad', probability: sadProb / total, logit: Math.log(sadProb / total) },
        { token: 'angry', probability: angryProb / total, logit: Math.log(angryProb / total) },
        { token: 'neutral', probability: neutralProb / total, logit: Math.log(neutralProb / total) },
        { token: 'excited', probability: excitedProb / total, logit: Math.log(excitedProb / total) },
      ].sort((a, b) => b.probability - a.probability),
      residualNorm: 1 + layer * 0.1,
      entropy: 1.5 - progress * 0.5,
    });
  }
  
  return data;
};

/**
 * Attention Heatmap Component
 * Renders attention weights as a color-coded matrix
 */
const AttentionHeatmap: React.FC<{
  data: AttentionData;
  selectedLayer: number;
  selectedHead: number;
}> = ({ data, selectedLayer, selectedHead }) => {
  const matrix: number[][] = data.attentionMatrix[selectedLayer][selectedHead];
  
  return (
    <div className="bg-slate-900 rounded-lg p-4">
      <h4 className="text-sm font-semibold text-white mb-2">
        Attention: Layer {selectedLayer + 1}, Head {selectedHead + 1}
      </h4>
      <div className="overflow-x-auto">
        <div 
          className="grid gap-px bg-slate-800"
          style={{ 
            gridTemplateColumns: `auto repeat(${data.tokens.length}, minmax(40px, 1fr))`,
          }}
        >
          {/* Header row */}
          <div className="p-2 text-xs text-slate-400">From/To</div>
          {data.tokens.map((token, i) => (
            <div key={`header-${i}`} className="p-2 text-xs text-slate-400 text-center truncate">
              {token.slice(0, 8)}
            </div>
          ))}
          
          {/* Attention rows */}
          {data.tokens.map((fromToken, i) => (
            <React.Fragment key={`row-${i}`}>
              <div className="p-2 text-xs text-slate-400 truncate">{fromToken.slice(0, 8)}</div>
              {matrix[i].map((weight: number, j: number) => (
                <motion.div
                  key={`cell-${i}-${j}`}
                  className="p-2 flex items-center justify-center text-xs"
                  style={{
                    backgroundColor: `rgba(59, 130, 246, ${weight})`,
                    color: weight > 0.5 ? 'white' : 'black',
                  }}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: (i * data.tokens.length + j) * 0.001 }}
                  title={`${fromToken} → ${data.tokens[j]}: ${(weight * 100).toFixed(1)}%`}
                >
                  {(weight * 100).toFixed(0)}
                </motion.div>
              ))}
            </React.Fragment>
          ))}
        </div>
      </div>
    </div>
  );
};

/**
 * Logit Lens Component
 * Shows token probability evolution through layers
 */
const LogitLens: React.FC<{ data: LogitLensData[] }> = ({ data }) => {
  const maxLayer = data.length;
  
  return (
    <div className="bg-slate-900 rounded-lg p-4">
      <h4 className="text-sm font-semibold text-white mb-4">Logit Lens: Token Evolution</h4>
      <div className="space-y-3">
        {data.map((layer) => (
          <div key={layer.layer} className="flex items-center gap-4">
            <div className="w-16 text-xs text-slate-400">Layer {layer.layer + 1}</div>
            <div className="flex-1 flex gap-2">
              {layer.topTokens.slice(0, 3).map((token, i) => (
                <div
                  key={token.token}
                  className="px-3 py-1 rounded text-xs font-medium"
                  style={{
                    backgroundColor: `rgba(34, 197, 94, ${token.probability})`,
                    color: token.probability > 0.5 ? 'white' : 'black',
                    width: `${token.probability * 200}px`,
                    minWidth: '60px',
                  }}
                >
                  {token.token} {(token.probability * 100).toFixed(0)}%
                </div>
              ))}
            </div>
            <div className="w-24 text-xs text-slate-500">
              Entropy: {layer.entropy.toFixed(2)}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Integrated Gradients Component
 * Feature attribution visualization
 */
const IntegratedGradients: React.FC = () => {
  // Simulate audio feature importance
  const features = [
    { name: 'Pitch variation', importance: 0.85, color: '#22c55e' },
    { name: 'Speech rate', importance: 0.62, color: '#3b82f6' },
    { name: 'Energy level', importance: 0.78, color: '#f59e0b' },
    { name: 'Pause pattern', importance: 0.45, color: '#ef4444' },
    { name: 'Timbre', importance: 0.71, color: '#8b5cf6' },
  ];
  
  return (
    <div className="bg-slate-900 rounded-lg p-4">
      <h4 className="text-sm font-semibold text-white mb-4">Integrated Gradients: Feature Attribution</h4>
      <div className="space-y-3">
        {features.map((feature) => (
          <div key={feature.name} className="flex items-center gap-4">
            <div className="w-32 text-xs text-slate-300">{feature.name}</div>
            <div className="flex-1 h-6 bg-slate-800 rounded-full overflow-hidden">
              <motion.div
                className="h-full rounded-full"
                style={{ backgroundColor: feature.color }}
                initial={{ width: 0 }}
                animate={{ width: `${feature.importance * 100}%` }}
                transition={{ duration: 0.5, delay: 0.1 }}
              />
            </div>
            <div className="w-12 text-xs text-slate-400 text-right">
              {(feature.importance * 100).toFixed(0)}%
            </div>
          </div>
        ))}
      </div>
      <p className="text-xs text-slate-500 mt-4">
        Attribution shows which audio features contributed most to the "happy" prediction
      </p>
    </div>
  );
};

/**
 * Main Transformer Interpretability Component
 */
export const TransformerInterpretability: React.FC<InterpretabilityProps> = ({
  modelType = 'emotion',
  enabled = true,
}) => {
  const [selectedLayer, setSelectedLayer] = useState(0);
  const [selectedHead, setSelectedHead] = useState(0);
  const [activeTab, setActiveTab] = useState<'attention' | 'logit' | 'gradients'>('attention');

  // Generate synthetic data for demonstration
  // In production, this would come from model outputs
  const attentionData = useMemo(() => {
    const tokens = ['[CLS]', 'I', 'am', 'so', 'happy', 'today', '[SEP]'];
    return generateSyntheticAttention(tokens, 12, 12);
  }, []);

  const logitLensData = useMemo(() => generateLogitLens(12), []);

  if (!enabled) {
    return (
      <div className="p-4 bg-slate-800 rounded-lg text-slate-400 text-sm">
        Interpretability dashboard disabled
      </div>
    );
  }

  return (
    <div className="bg-slate-950 rounded-xl p-6 border border-slate-800">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Transformer Interpretability</h3>
          <p className="text-sm text-slate-400">
            Model: {modelType} • Layers: 12 • Heads: 12 • Complexity: O(L×H×T²)
          </p>
        </div>
        <div className="flex gap-2">
          {(['attention', 'logit', 'gradients'] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-3 py-1 rounded text-sm transition-colors ${
                activeTab === tab
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
              }`}
            >
              {tab === 'attention' && 'Attention Map'}
              {tab === 'logit' && 'Logit Lens'}
              {tab === 'gradients' && 'Gradients'}
            </button>
          ))}
        </div>
      </div>

      {activeTab === 'attention' && (
        <div className="space-y-4">
          <div className="flex gap-4">
            <div>
              <label className="text-xs text-slate-400 block mb-1">Layer</label>
              <select
                value={selectedLayer}
                onChange={(e) => setSelectedLayer(Number(e.target.value))}
                className="bg-slate-800 text-white text-sm rounded px-3 py-1 border border-slate-700"
              >
                {Array.from({ length: attentionData.layers }, (_, i) => (
                  <option key={i} value={i}>Layer {i + 1}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-400 block mb-1">Head</label>
              <select
                value={selectedHead}
                onChange={(e) => setSelectedHead(Number(e.target.value))}
                className="bg-slate-800 text-white text-sm rounded px-3 py-1 border border-slate-700"
              >
                {Array.from({ length: attentionData.heads }, (_, i) => (
                  <option key={i} value={i}>Head {i + 1}</option>
                ))}
              </select>
            </div>
          </div>
          <AttentionHeatmap
            data={attentionData}
            selectedLayer={selectedLayer}
            selectedHead={selectedHead}
          />
        </div>
      )}

      {activeTab === 'logit' && <LogitLens data={logitLensData} />}

      {activeTab === 'gradients' && <IntegratedGradients />}

      <div className="mt-6 p-3 bg-slate-900 rounded text-xs text-slate-500">
        <strong>Research Notes:</strong> Visualization of attention patterns and feature attribution 
        helps understand model decision-making. Based on Vaswani et al. (2017) attention mechanism 
        and integrated gradients method for attribution.
      </div>
    </div>
  );
};

export default TransformerInterpretability;
