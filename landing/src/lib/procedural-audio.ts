export class ProceduralAudioEngine {
  private audioContext: AudioContext | null = null;
  private masterGain: GainNode | null = null;
  private isInitialized = false;
  
  async init() {
    if (this.isInitialized) return;
    
    this.audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
    this.masterGain = this.audioContext.createGain();
    this.masterGain.gain.value = 0.3;
    this.masterGain.connect(this.audioContext.destination);
    
    this.isInitialized = true;
  }
  
  // AI "thinking" sound - FM synthesis
  generateThinkingSound(duration: number = 2000) {
    if (!this.audioContext || !this.masterGain) return;
    
    const now = this.audioContext.currentTime;
    
    // Carrier oscillator
    const carrier = this.audioContext.createOscillator();
    carrier.type = 'sawtooth';
    carrier.frequency.setValueAtTime(100, now);
    carrier.frequency.exponentialRampToValueAtTime(800, now + duration / 1000);
    
    // Modulator for FM effect
    const modulator = this.audioContext.createOscillator();
    modulator.type = 'sine';
    modulator.frequency.value = 50;
    
    const modGain = this.audioContext.createGain();
    modGain.gain.value = 200;
    
    modulator.connect(modGain);
    modGain.connect(carrier.frequency);
    
    // Filter for robotic texture
    const filter = this.audioContext.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(400, now);
    filter.frequency.linearRampToValueAtTime(1200, now + duration / 1000);
    filter.Q.value = 15;
    
    // Envelope
    const envelope = this.audioContext.createGain();
    envelope.gain.setValueAtTime(0, now);
    envelope.gain.linearRampToValueAtTime(0.3, now + 0.1);
    envelope.gain.exponentialRampToValueAtTime(0.01, now + duration / 1000);
    
    // Connect graph
    carrier.connect(filter);
    filter.connect(envelope);
    envelope.connect(this.masterGain);
    
    // Start
    carrier.start(now);
    modulator.start(now);
    carrier.stop(now + duration / 1000);
    modulator.stop(now + duration / 1000);
    
    return {
      stop: () => {
        carrier.stop();
        modulator.stop();
      }
    };
  }
  
  // Activation ping - spatial audio
  generateActivationPing(x: number = 0, y: number = 0, z: number = 0) {
    if (!this.audioContext || !this.masterGain) return;
    
    const now = this.audioContext.currentTime;
    
    // Create spatial panner
    const panner = this.audioContext.createPanner();
    panner.panningModel = 'HRTF';
    panner.distanceModel = 'inverse';
    panner.positionX.value = x;
    panner.positionY.value = y;
    panner.positionZ.value = z;
    panner.connect(this.masterGain);
    
    // Oscillator with frequency sweep
    const osc = this.audioContext.createOscillator();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(880, now);
    osc.frequency.exponentialRampToValueAtTime(440, now + 0.1);
    
    // Envelope
    const gain = this.audioContext.createGain();
    gain.gain.setValueAtTime(0.3, now);
    gain.gain.exponentialRampToValueAtTime(0.01, now + 0.3);
    
    osc.connect(gain);
    gain.connect(panner);
    
    osc.start(now);
    osc.stop(now + 0.3);
  }
  
  // Voice activation chord
  generateActivationChord() {
    if (!this.audioContext || !this.masterGain) return;
    
    const now = this.audioContext.currentTime;
    const frequencies = [523.25, 659.25, 783.99]; // C major chord
    
    frequencies.forEach((freq, i) => {
      const osc = this.audioContext!.createOscillator();
      osc.type = 'sine';
      osc.frequency.value = freq;
      
      const gain = this.audioContext!.createGain();
      gain.gain.setValueAtTime(0, now);
      gain.gain.linearRampToValueAtTime(0.2, now + 0.05 + i * 0.05);
      gain.gain.exponentialRampToValueAtTime(0.01, now + 0.5);
      
      osc.connect(gain);
      gain.connect(this.masterGain!);
      
      osc.start(now + i * 0.05);
      osc.stop(now + 0.5);
    });
  }
}
