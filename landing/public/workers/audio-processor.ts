// Web Worker for FFT audio processing
// Place this file in public/ or use with worker-loader

interface FFTData {
  frequencyData: Float32Array;
  sampleRate: number;
}

interface FFTResult {
  processed: Float32Array;
  dominantFrequency: number;
  amplitude: number;
}

function performFFT(input: Float32Array): Float32Array {
  // Simple FFT implementation for audio visualization
  const N = input.length;
  const output = new Float32Array(N);
  
  // Copy input
  for (let i = 0; i < N; i++) {
    output[i] = input[i];
  }
  
  // Perform FFT (Cooley-Tukey algorithm)
  const bits = Math.log2(N);
  
  // Bit reversal
  for (let i = 0; i < N; i++) {
    let j = 0;
    for (let k = 0; k < bits; k++) {
      j = (j << 1) | ((i >> k) & 1);
    }
    if (j > i) {
      [output[i], output[j]] = [output[j], output[i]];
    }
  }
  
  // FFT computation
  for (let s = 1; s <= bits; s++) {
    const m = 1 << s;
    const wm_real = Math.cos(-2 * Math.PI / m);
    const wm_imag = Math.sin(-2 * Math.PI / m);
    
    for (let k = 0; k < N; k += m) {
      let w_real = 1;
      let w_imag = 0;
      
      for (let j = 0; j < m / 2; j++) {
        const t_real = w_real * output[k + j + m / 2] - w_imag * 0;
        const t_imag = w_real * 0 + w_imag * output[k + j + m / 2];
        const u_real = output[k + j];
        const u_imag = 0;
        
        output[k + j] = u_real + t_real;
        output[k + j + m / 2] = u_real - t_real;
        
        const next_w_real = w_real * wm_real - w_imag * wm_imag;
        w_imag = w_real * wm_imag + w_imag * wm_real;
        w_real = next_w_real;
      }
    }
  }
  
  // Calculate magnitude
  const magnitude = new Float32Array(N / 2);
  for (let i = 0; i < N / 2; i++) {
    magnitude[i] = Math.sqrt(output[i * 2] * output[i * 2] + output[i * 2 + 1] * output[i * 2 + 1]);
  }
  
  return magnitude;
}

self.onmessage = (event: MessageEvent<FFTData>) => {
  const { frequencyData, sampleRate } = event.data;
  
  try {
    // Perform FFT processing
    const processed = performFFT(frequencyData);
    
    // Find dominant frequency
    let maxAmplitude = 0;
    let dominantIndex = 0;
    
    for (let i = 0; i < processed.length; i++) {
      if (processed[i] > maxAmplitude) {
        maxAmplitude = processed[i];
        dominantIndex = i;
      }
    }
    
    const dominantFrequency = (dominantIndex * sampleRate) / (frequencyData.length * 2);
    
    const result: FFTResult = {
      processed,
      dominantFrequency,
      amplitude: maxAmplitude
    };
    
    // Transfer the result back (zero-copy with Transferable Objects)
    self.postMessage(result, { transfer: [processed.buffer] } as any);
  } catch (error) {
    self.postMessage({ error: (error as Error).message });
  }
};

export {};
