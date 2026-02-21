import Image from "next/image";
import { 
  Mic, 
  Volume2, 
  Brain, 
  Sparkles, 
  Zap, 
  Shield, 
  Github, 
  ArrowRight,
  Server,
  Cpu,
  Globe
} from "lucide-react";

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 via-slate-800 to-slate-900 text-white">
      {/* Hero Section */}
      <header className="container mx-auto px-6 py-20 text-center">
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/20 border border-blue-400/30 mb-8">
          <Sparkles className="w-4 h-4 text-blue-400" />
          <span className="text-sm font-medium text-blue-300">Open Source AI Platform</span>
        </div>
        
        <h1 className="text-5xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
          VoiceForge
        </h1>
        
        <p className="text-xl md:text-2xl text-slate-300 max-w-3xl mx-auto mb-8">
          Enterprise-grade Speech-to-Text, Text-to-Speech, and Multimodal Emotion Recognition. 
          <span className="text-blue-400 font-semibold">100% Private. Zero API Costs.</span>
        </p>
        
        <div className="flex flex-wrap justify-center gap-4 mb-12">
          <a 
            href="https://github.com/yourusername/voiceforge" 
            className="flex items-center gap-2 px-8 py-4 bg-blue-600 hover:bg-blue-700 rounded-lg font-semibold transition-colors"
          >
            <Github className="w-5 h-5" />
            View on GitHub
          </a>
          <a 
            href="#features" 
            className="flex items-center gap-2 px-8 py-4 bg-slate-700 hover:bg-slate-600 rounded-lg font-semibold transition-colors"
          >
            Explore Features
            <ArrowRight className="w-5 h-5" />
          </a>
        </div>
        
        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8 max-w-4xl mx-auto mt-16">
          <div className="text-center">
            <div className="text-3xl font-bold text-blue-400">10-60x</div>
            <div className="text-sm text-slate-400">Faster with GPU</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-purple-400">0.73s</div>
            <div className="text-sm text-slate-400">STT Latency</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-pink-400">100%</div>
            <div className="text-sm text-slate-400">Open Source</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-green-400">Zero</div>
            <div className="text-sm text-slate-400">API Costs</div>
          </div>
        </div>
      </header>

      {/* Features Section */}
      <section id="features" className="container mx-auto px-6 py-20">
        <h2 className="text-4xl font-bold text-center mb-4">Core Capabilities</h2>
        <p className="text-slate-400 text-center mb-16 max-w-2xl mx-auto">
          State-of-the-art AI models running locally on your hardware
        </p>
        
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {/* STT */}
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 hover:border-blue-500/50 transition-colors">
            <div className="w-12 h-12 bg-blue-500/20 rounded-lg flex items-center justify-center mb-4">
              <Mic className="w-6 h-6 text-blue-400" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Speech-to-Text</h3>
            <p className="text-slate-400 mb-4">
              Whisper-base model with CUDA acceleration. 0.73s transcription for 1-minute audio.
            </p>
            <ul className="text-sm text-slate-500 space-y-1">
              <li>• 10 languages supported</li>
              <li>• Real-time WebSocket streaming</li>
              <li>• Speaker diarization</li>
            </ul>
          </div>

          {/* TTS */}
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 hover:border-purple-500/50 transition-colors">
            <div className="w-12 h-12 bg-purple-500/20 rounded-lg flex items-center justify-center mb-4">
              <Volume2 className="w-6 h-6 text-purple-400" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Text-to-Speech</h3>
            <p className="text-slate-400 mb-4">
              Kokoro 82M parameter model. High-quality neural voices with sub-second synthesis.
            </p>
            <ul className="text-sm text-slate-500 space-y-1">
              <li>• Multiple voice personas</li>
              <li>• Batch processing</li>
              <li>• SSML support</li>
            </ul>
          </div>

          {/* Voice Agent */}
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 hover:border-green-500/50 transition-colors">
            <div className="w-12 h-12 bg-green-500/20 rounded-lg flex items-center justify-center mb-4">
              <Brain className="w-6 h-6 text-green-400" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Voice Agent</h3>
            <p className="text-slate-400 mb-4">
              Conversational AI with Llama 3.2. Natural voice interactions with memory.
            </p>
            <ul className="text-sm text-slate-500 space-y-1">
              <li>• Context-aware responses</li>
              <li>• Function calling</li>
              <li>• Multi-turn conversations</li>
            </ul>
          </div>

          {/* Emotion AI */}
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 hover:border-pink-500/50 transition-colors">
            <div className="w-12 h-12 bg-pink-500/20 rounded-lg flex items-center justify-center mb-4">
              <Sparkles className="w-6 h-6 text-pink-400" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Emotion Recognition</h3>
            <p className="text-slate-400 mb-4">
              ConvNeXt-based emotion detection. Real-time sentiment analysis from voice and video.
            </p>
            <ul className="text-sm text-slate-500 space-y-1">
              <li>• 7 emotion categories</li>
              <li>• Facial expression analysis</li>
              <li>• Tone detection</li>
            </ul>
          </div>

          {/* Performance */}
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 hover:border-yellow-500/50 transition-colors">
            <div className="w-12 h-12 bg-yellow-500/20 rounded-lg flex items-center justify-center mb-4">
              <Zap className="w-6 h-6 text-yellow-400" />
            </div>
            <h3 className="text-xl font-semibold mb-2">GPU Optimized</h3>
            <p className="text-slate-400 mb-4">
              CUDA-accelerated inference with automatic batching and model quantization.
            </p>
            <ul className="text-sm text-slate-500 space-y-1">
              <li>• INT8 quantization</li>
              <li>• Dynamic batching</li>
              <li>• Multi-tier caching</li>
            </ul>
          </div>

          {/* Security */}
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 hover:border-red-500/50 transition-colors">
            <div className="w-12 h-12 bg-red-500/20 rounded-lg flex items-center justify-center mb-4">
              <Shield className="w-6 h-6 text-red-400" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Privacy First</h3>
            <p className="text-slate-400 mb-4">
              Local processing with PII detection. Your data never leaves your infrastructure.
            </p>
            <ul className="text-sm text-slate-500 space-y-1">
              <li>• Presidio PII detection</li>
              <li>• JWT authentication</li>
              <li>• API key management</li>
            </ul>
          </div>
        </div>
      </section>

      {/* Tech Stack */}
      <section className="container mx-auto px-6 py-20">
        <h2 className="text-4xl font-bold text-center mb-4">Built With</h2>
        <p className="text-slate-400 text-center mb-12">
          Production-grade stack for enterprise deployment
        </p>
        
        <div className="flex flex-wrap justify-center gap-6">
          {[
            { name: "FastAPI", icon: <Server className="w-5 h-5" />, color: "bg-green-500/20 text-green-400" },
            { name: "PyTorch", icon: <Cpu className="w-5 h-5" />, color: "bg-orange-500/20 text-orange-400" },
            { name: "CUDA", icon: <Zap className="w-5 h-5" />, color: "bg-blue-500/20 text-blue-400" },
            { name: "Whisper", icon: <Mic className="w-5 h-5" />, color: "bg-purple-500/20 text-purple-400" },
            { name: "Docker", icon: <Globe className="w-5 h-5" />, color: "bg-cyan-500/20 text-cyan-400" },
            { name: "Next.js", icon: <Sparkles className="w-5 h-5" />, color: "bg-white/20 text-white" },
          ].map((tech) => (
            <div key={tech.name} className={`flex items-center gap-2 px-4 py-2 rounded-lg ${tech.color} border border-current/20`}>
              {tech.icon}
              <span className="font-medium">{tech.name}</span>
            </div>
          ))}
        </div>
      </section>

      {/* Deployment */}
      <section className="container mx-auto px-6 py-20">
        <div className="bg-gradient-to-r from-blue-900/50 to-purple-900/50 rounded-2xl p-12 border border-blue-500/20">
          <h2 className="text-3xl font-bold mb-6">Deploy Anywhere</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div>
              <h3 className="font-semibold mb-2 text-blue-400">Docker</h3>
              <p className="text-slate-400 text-sm">
                One-command deployment with Docker Compose. Includes PostgreSQL, Redis, and monitoring.
              </p>
            </div>
            <div>
              <h3 className="font-semibold mb-2 text-purple-400">Kubernetes</h3>
              <p className="text-slate-400 text-sm">
                Production Helm charts with auto-scaling, GPU scheduling, and persistent volumes.
              </p>
            </div>
            <div>
              <h3 className="font-semibold mb-2 text-pink-400">Bare Metal</h3>
              <p className="text-slate-400 text-sm">
                Direct installation on Ubuntu/Windows. Optimized for GTX 1060+ and RTX series.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="container mx-auto px-6 py-12 border-t border-slate-800">
        <div className="flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="text-slate-400">
            © 2026 VoiceForge. Open source under MIT license.
          </div>
          <div className="flex gap-6">
            <a href="#" className="text-slate-400 hover:text-white transition-colors">Documentation</a>
            <a href="#" className="text-slate-400 hover:text-white transition-colors">API Reference</a>
            <a href="#" className="text-slate-400 hover:text-white transition-colors">GitHub</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
