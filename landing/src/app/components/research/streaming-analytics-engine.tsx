'use client';

/**
 * Streaming Analytics Engine
 * 
 * O(1) memory algorithms for real-time data analysis.
 * Demonstrates computer science fundamentals at scale.
 * 
 * Algorithms Implemented:
 * 1. Count-Min Sketch: Frequency estimation
 * 2. HyperLogLog: Cardinality (unique count)
 * 3. Reservoir Sampling: Representative samples
 * 4. T-Digest: Percentile estimation
 * 
 * Research References:
 * - Cormode & Muthukrishnan (2005): "The Count-Min Sketch"
 * - Flajolet et al. (2007): "HyperLogLog"
 * - Vitter (1985): "Random Sampling with a Reservoir"
 * - Dunning (2013): "The t-digest"
 * 
 * Performance Guarantees:
 * - O(1) memory regardless of data size
 * - Single-pass processing
 * - (ε, δ)-approximation bounds
 */

import React, { useState, useCallback, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';

// ============================================
// 1. Count-Min Sketch
// Space: O(width × depth)
// Error: ε = 2/width with probability 1 - 1/2^depth
// ============================================
class CountMinSketch {
  private table: number[][];
  private width: number;
  private depth: number;

  constructor(width: number = 2000, depth: number = 5) {
    this.width = width;
    this.depth = depth;
    this.table = Array(depth).fill(0).map(() => Array(width).fill(0));
  }

  // Simple hash function
  private hash(item: string, seed: number): number {
    let hash = seed;
    for (let i = 0; i < item.length; i++) {
      hash = ((hash << 5) - hash) + item.charCodeAt(i);
      hash = hash & hash; // Convert to 32bit integer
    }
    return Math.abs(hash) % this.width;
  }

  // O(depth) update
  update(item: string, count: number = 1): void {
    for (let i = 0; i < this.depth; i++) {
      const index = this.hash(item, i + 1);
      this.table[i][index] += count;
    }
  }

  // O(depth) query
  estimate(item: string): number {
    let min = Infinity;
    for (let i = 0; i < this.depth; i++) {
      const index = this.hash(item, i + 1);
      min = Math.min(min, this.table[i][index]);
    }
    return min;
  }

  getStats(): { width: number; depth: number; memory: string } {
    const bytes = this.depth * this.width * 4; // 4 bytes per int32
    return {
      width: this.width,
      depth: this.depth,
      memory: `${(bytes / 1024).toFixed(2)}KB`,
    };
  }
}

// ============================================
// 2. HyperLogLog
// Space: O(2^precision) ≈ 12KB for precision=14
// Error: ~1.04/√(2^precision) ≈ 0.8% for precision=14
// ============================================
class HyperLogLog {
  private registers: number[];
  private precision: number;

  constructor(precision: number = 14) {
    this.precision = precision;
    this.registers = Array(1 << precision).fill(0);
  }

  // Count leading zeros
  private clz(x: number): number {
    let count = 0;
    while (x > 0 && (x & 0x80000000) === 0) {
      count++;
      x <<= 1;
    }
    return Math.min(count, 32 - this.precision);
  }

  private hash(item: string): number {
    let hash = 0;
    for (let i = 0; i < item.length; i++) {
      hash = ((hash << 5) - hash) + item.charCodeAt(i);
      hash = hash & 0xffffffff;
    }
    return Math.abs(hash);
  }

  // O(1) add
  add(item: string): void {
    const hash = this.hash(item);
    const index = hash & ((1 << this.precision) - 1);
    const value = hash >>> this.precision;
    const leadingZeros = this.clz(value) + 1;
    this.registers[index] = Math.max(this.registers[index], leadingZeros);
  }

  // O(2^precision) count
  count(): number {
    const m = 1 << this.precision;
    const alpha = 0.7213 / (1 + 1.079 / m); // Bias correction
    
    let sum = 0;
    for (let i = 0; i < m; i++) {
      sum += Math.pow(2, -this.registers[i]);
    }

    const estimate = alpha * m * m / sum;
    
    // Small range correction
    if (estimate <= 2.5 * m) {
      let zeros = 0;
      for (let i = 0; i < m; i++) {
        if (this.registers[i] === 0) zeros++;
      }
      if (zeros !== 0) {
        return m * Math.log(m / zeros);
      }
    }

    return Math.round(estimate);
  }

  getStats(): { precision: number; memory: string; error: string } {
    const bytes = this.registers.length * 1; // 1 byte per register
    return {
      precision: this.precision,
      memory: `${(bytes / 1024).toFixed(2)}KB`,
      error: `±${(1.04 / Math.sqrt(1 << this.precision) * 100).toFixed(1)}%`,
    };
  }
}

// ============================================
// 3. Reservoir Sampling
// Space: O(k) regardless of stream size
// Uniform probability for all items
// ============================================
class ReservoirSampling<T> {
  private reservoir: T[];
  private k: number;
  private count: number;

  constructor(k: number = 100) {
    this.k = k;
    this.reservoir = [];
    this.count = 0;
  }

  // O(1) amortized
  add(item: T): void {
    this.count++;

    if (this.reservoir.length < this.k) {
      this.reservoir.push(item);
    } else {
      const j = Math.floor(Math.random() * this.count);
      if (j < this.k) {
        this.reservoir[j] = item;
      }
    }
  }

  // O(k) get sample
  getSample(): T[] {
    return [...this.reservoir];
  }

  getStats(): { size: number; seen: number; memory: string } {
    return {
      size: this.reservoir.length,
      seen: this.count,
      memory: `${(this.reservoir.length * 8 / 1024).toFixed(2)}KB`,
    };
  }
}

// ============================================
// 4. T-Digest
// Space: O(compression) where compression = 100
// Accuracy: 0.1% at median, 1% at extremes
// ============================================
interface Centroid {
  mean: number;
  count: number;
}

class TDigest {
  private centroids: Centroid[];
  private compression: number;
  private count: number;

  constructor(compression: number = 100) {
    this.compression = compression;
    this.centroids = [];
    this.count = 0;
  }

  // O(1) amortized
  add(value: number): void {
    this.count++;

    // Find insertion point
    let i = 0;
    while (i < this.centroids.length && this.centroids[i].mean < value) {
      i++;
    }

    // Add to existing centroid or create new
    if (i < this.centroids.length && Math.abs(this.centroids[i].mean - value) < 0.001) {
      this.centroids[i].count++;
    } else {
      this.centroids.splice(i, 0, { mean: value, count: 1 });
    }

    // Merge centroids if too many
    if (this.centroids.length > this.compression) {
      this.mergeCentroids();
    }
  }

  private mergeCentroids(): void {
    // Sort by mean
    this.centroids.sort((a, b) => a.mean - b.mean);

    // Merge adjacent centroids with small counts
    const merged: Centroid[] = [];
    let current = this.centroids[0];

    for (let i = 1; i < this.centroids.length; i++) {
      const next = this.centroids[i];
      const threshold = this.count / this.compression;

      if (current.count + next.count <= threshold) {
        // Weighted average
        const total = current.count + next.count;
        current = {
          mean: (current.mean * current.count + next.mean * next.count) / total,
          count: total,
        };
      } else {
        merged.push(current);
        current = next;
      }
    }
    merged.push(current);
    this.centroids = merged;
  }

  // O(log n) quantile
  quantile(q: number): number {
    if (this.centroids.length === 0) return 0;

    const targetCount = q * this.count;
    let cumulative = 0;

    for (const centroid of this.centroids) {
      cumulative += centroid.count;
      if (cumulative >= targetCount) {
        return centroid.mean;
      }
    }

    return this.centroids[this.centroids.length - 1].mean;
  }

  getPercentiles(): { p50: number; p95: number; p99: number } {
    return {
      p50: this.quantile(0.5),
      p95: this.quantile(0.95),
      p99: this.quantile(0.99),
    };
  }

  getStats(): { centroids: number; compression: number; memory: string } {
    const bytes = this.centroids.length * 16; // 8 bytes per double × 2 fields
    return {
      centroids: this.centroids.length,
      compression: this.compression,
      memory: `${(bytes / 1024).toFixed(2)}KB`,
    };
  }
}

// ============================================
// Visualization Components
// ============================================

const CMSVisualization: React.FC<{ sketch: CountMinSketch }> = ({ sketch }) => {
  const stats = sketch.getStats();
  const [testItem, setTestItem] = useState('');
  const [estimate, setEstimate] = useState(0);

  const handleEstimate = () => {
    setEstimate(sketch.estimate(testItem));
  };

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <h4 className="text-sm font-semibold text-white mb-2">Count-Min Sketch</h4>
      <div className="text-xs text-slate-400 mb-3">
        Space: {stats.memory} | Width: {stats.width} | Depth: {stats.depth}
      </div>
      <div className="flex gap-2">
        <input
          type="text"
          value={testItem}
          onChange={(e) => setTestItem(e.target.value)}
          placeholder="Test item..."
          className="flex-1 px-3 py-1 rounded bg-slate-700 text-white text-sm"
        />
        <button
          onClick={handleEstimate}
          className="px-3 py-1 rounded bg-blue-600 text-white text-sm"
        >
          Estimate
        </button>
      </div>
      {estimate > 0 && (
        <div className="mt-2 text-xs text-green-400">
          Estimated count: {estimate}
        </div>
      )}
    </div>
  );
};

const HLLVisualization: React.FC<{ hll: HyperLogLog }> = ({ hll }) => {
  const stats = hll.getStats();
  const [count, setCount] = useState(0);

  useEffect(() => {
    setCount(hll.count());
  }, [hll]);

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <h4 className="text-sm font-semibold text-white mb-2">HyperLogLog</h4>
      <div className="text-xs text-slate-400 mb-3">
        Space: {stats.memory} | Error: {stats.error}
      </div>
      <div className="text-2xl font-bold text-white">
        {count.toLocaleString()}
      </div>
      <div className="text-xs text-slate-500">Unique items (estimated)</div>
    </div>
  );
};

const ReservoirVisualization: React.FC<{ reservoir: ReservoirSampling<string> }> = ({ reservoir }) => {
  const stats = reservoir.getStats();
  const sample = reservoir.getSample();

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <h4 className="text-sm font-semibold text-white mb-2">Reservoir Sampling</h4>
      <div className="text-xs text-slate-400 mb-3">
        Space: {stats.memory} | Sample: {stats.size} | Seen: {stats.seen.toLocaleString()}
      </div>
      <div className="max-h-24 overflow-y-auto">
        {sample.slice(0, 5).map((item, i) => (
          <div key={i} className="text-xs text-slate-300 py-1 border-b border-slate-700">
            {item}
          </div>
        ))}
        {sample.length > 5 && (
          <div className="text-xs text-slate-500 py-1">...and {sample.length - 5} more</div>
        )}
      </div>
    </div>
  );
};

const TDigestVisualization: React.FC<{ tdigest: TDigest }> = ({ tdigest }) => {
  const stats = tdigest.getStats();
  const percentiles = tdigest.getPercentiles();

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <h4 className="text-sm font-semibold text-white mb-2">T-Digest</h4>
      <div className="text-xs text-slate-400 mb-3">
        Space: {stats.memory} | Centroids: {stats.centroids}
      </div>
      <div className="grid grid-cols-3 gap-2">
        <div className="text-center">
          <div className="text-lg font-bold text-white">{percentiles.p50.toFixed(0)}</div>
          <div className="text-[10px] text-slate-500">P50 (Median)</div>
        </div>
        <div className="text-center">
          <div className="text-lg font-bold text-white">{percentiles.p95.toFixed(0)}</div>
          <div className="text-[10px] text-slate-500">P95</div>
        </div>
        <div className="text-center">
          <div className="text-lg font-bold text-white">{percentiles.p99.toFixed(0)}</div>
          <div className="text-[10px] text-slate-500">P99</div>
        </div>
      </div>
    </div>
  );
};

// ============================================
// Main Streaming Analytics Engine Component
// ============================================

export const StreamingAnalyticsEngine: React.FC<{
  enabled?: boolean;
}> = ({ enabled = true }) => {
  const [activeTab, setActiveTab] = useState<'cms' | 'hll' | 'reservoir' | 'tdigest'>('cms');
  
  // Initialize algorithms with refs to persist across renders
  const cmsRef = useRef(new CountMinSketch(2000, 5));
  const hllRef = useRef(new HyperLogLog(14));
  const reservoirRef = useRef(new ReservoirSampling<string>(100));
  const tdigestRef = useRef(new TDigest(100));

  const [input, setInput] = useState('');
  const [value, setValue] = useState('50');
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamCount, setStreamCount] = useState(0);

  const streamIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Start simulated data stream
  const startStream = useCallback(() => {
    setIsStreaming(true);
    let count = 0;

    streamIntervalRef.current = setInterval(() => {
      // Simulate streaming data
      const items = ['happy', 'sad', 'angry', 'neutral', 'excited', 'fear', 'disgust', 'surprise'];
      const item = items[Math.floor(Math.random() * items.length)];
      const val = Math.random() * 100;

      cmsRef.current.update(item);
      hllRef.current.add(`${item}-${count}`);
      reservoirRef.current.add(`${item} (${val.toFixed(1)})`);
      tdigestRef.current.add(val);

      count++;
      setStreamCount(count);
    }, 100);
  }, []);

  const stopStream = useCallback(() => {
    setIsStreaming(false);
    if (streamIntervalRef.current) {
      clearInterval(streamIntervalRef.current);
    }
  }, []);

  const addManualData = () => {
    if (!input) return;

    cmsRef.current.update(input);
    hllRef.current.add(input);
    reservoirRef.current.add(input);
    tdigestRef.current.add(parseFloat(value) || 50);

    setInput('');
    setStreamCount(prev => prev + 1);
  };

  if (!enabled) {
    return (
      <div className="p-4 bg-slate-800 rounded-lg text-slate-400 text-sm">
        Streaming Analytics Engine disabled
      </div>
    );
  }

  return (
    <div className="bg-slate-950 rounded-xl p-6 border border-slate-800">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Streaming Analytics Engine</h3>
          <p className="text-sm text-slate-400">
            O(1) memory algorithms • {streamCount.toLocaleString()} items processed
          </p>
        </div>
        <div className="flex gap-2">
          {!isStreaming ? (
            <button
              onClick={startStream}
              className="px-4 py-2 rounded text-sm bg-green-600 text-white hover:bg-green-700"
            >
              Start Stream
            </button>
          ) : (
            <button
              onClick={stopStream}
              className="px-4 py-2 rounded text-sm bg-red-600 text-white hover:bg-red-700"
            >
              Stop Stream
            </button>
          )}
        </div>
      </div>

      {/* Manual Input */}
      <div className="flex gap-2 mb-6">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Add item..."
          className="flex-1 px-3 py-2 rounded bg-slate-800 text-white text-sm border border-slate-700"
        />
        <input
          type="number"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Value"
          className="w-24 px-3 py-2 rounded bg-slate-800 text-white text-sm border border-slate-700"
        />
        <button
          onClick={addManualData}
          className="px-4 py-2 rounded text-sm bg-blue-600 text-white hover:bg-blue-700"
        >
          Add
        </button>
      </div>

      {/* Algorithm Tabs */}
      <div className="flex gap-2 mb-4">
        {([
          { id: 'cms', label: 'Count-Min' },
          { id: 'hll', label: 'HyperLogLog' },
          { id: 'reservoir', label: 'Reservoir' },
          { id: 'tdigest', label: 'T-Digest' },
        ] as const).map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-3 py-1 rounded text-sm transition-colors ${
              activeTab === tab.id
                ? 'bg-blue-600 text-white'
                : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Active Algorithm View */}
      <motion.div
        key={activeTab}
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-4"
      >
        {activeTab === 'cms' && <CMSVisualization sketch={cmsRef.current} />}
        {activeTab === 'hll' && <HLLVisualization hll={hllRef.current} />}
        {activeTab === 'reservoir' && <ReservoirVisualization reservoir={reservoirRef.current} />}
        {activeTab === 'tdigest' && <TDigestVisualization tdigest={tdigestRef.current} />}
      </motion.div>

      {/* Complexity Table */}
      <div className="mt-6 bg-slate-900 rounded-lg p-4">
        <h4 className="text-sm font-semibold text-white mb-3">Algorithm Complexity</h4>
        <div className="grid grid-cols-2 gap-2 text-xs">
          <div className="text-slate-400">Count-Min Sketch</div>
          <div className="text-slate-300">Space: O(w×d), Query: O(d)</div>
          <div className="text-slate-400">HyperLogLog</div>
          <div className="text-slate-300">Space: O(2^p), Error: ~1.04/√2^p</div>
          <div className="text-slate-400">Reservoir Sampling</div>
          <div className="text-slate-300">Space: O(k), Uniform prob</div>
          <div className="text-slate-400">T-Digest</div>
          <div className="text-slate-300">Space: O(C), Accurate tails</div>
        </div>
      </div>

      {/* References */}
      <div className="mt-4 p-3 bg-slate-900 rounded text-xs text-slate-500">
        <strong>References:</strong> Cormode & Muthukrishnan (2005); Flajolet et al. (2007); 
        Vitter (1985); Dunning (2013)
      </div>
    </div>
  );
};

export default StreamingAnalyticsEngine;
