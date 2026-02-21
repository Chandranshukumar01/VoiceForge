// CSS Houdini Paint Worklet - Procedural noise generation
// Runs in separate thread for performance

class VoiceForgeNoisePaint {
  static get inputProperties() {
    return ['--noise-color', '--noise-intensity', '--audio-level'];
  }

  paint(ctx, geom, properties) {
    const color = properties.get('--noise-color').toString() || '#3b82f6';
    const intensity = parseFloat(properties.get('--noise-intensity')) || 0.5;
    const audioLevel = parseFloat(properties.get('--audio-level')) || 0;
    
    const width = geom.width;
    const height = geom.height;
    
    const imageData = ctx.createImageData(width, height);
    const data = imageData.data;
    
    for (let i = 0; i < data.length; i += 4) {
      const noise = Math.random() * intensity * (1 + audioLevel);
      
      const r = parseInt(color.slice(1, 3), 16);
      const g = parseInt(color.slice(3, 5), 16);
      const b = parseInt(color.slice(5, 7), 16);
      
      data[i] = r * noise;
      data[i + 1] = g * noise;
      data[i + 2] = b * noise;
      data[i + 3] = 255;
    }
    
    ctx.putImageData(imageData, 0, 0);
  }
}

registerPaint('voiceforge-noise', VoiceForgeNoisePaint);
