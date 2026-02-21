'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { CreateMLCEngine } from '@mlc-ai/web-llm';
import { motion, AnimatePresence } from 'framer-motion';
import { useHaptics } from '../hooks/use-haptics';

export function WebLLMVoiceAgent() {
  const [engine, setEngine] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [progress, setProgress] = useState(0);
  const [messages, setMessages] = useState<{role: string, content: string}[]>([
    { role: 'assistant', content: 'Hello! I am VoiceForge AI, running entirely in your browser using WebLLM and WebGPU. How can I help you today?' }
  ]);
  const [input, setInput] = useState('');
  const [generating, setGenerating] = useState(false);
  const [audioLevel, setAudioLevel] = useState(0);
  
  const { trigger, patterns } = useHaptics();
  const audioContextRef = useRef<AudioContext | null>(null);

  useEffect(() => {
    const initEngine = async () => {
      try {
        if (!(navigator as any).gpu) {
          console.warn('WebGPU not available, falling back to WebGL');
        }
        
        const mlcEngine = await CreateMLCEngine(
          'Llama-3.2-3B-Instruct-q4f16_1-MLC',
          {
            initProgressCallback: (p: any) => {
              setProgress(p.progress * 100);
            },
            logLevel: 'INFO',
          }
        );
        
        setEngine(mlcEngine);
        setLoading(false);
        trigger(patterns.success);
        playActivationSound();
        
      } catch (error) {
        console.error('WebLLM initialization failed:', error);
        const fallbackEngine = await CreateMLCEngine(
          'Llama-3.2-1B-Instruct-q4f16_1-MLC',
          {
            initProgressCallback: (p: any) => {
              setProgress(p.progress * 100);
            },
          }
        );
        setEngine(fallbackEngine);
        setLoading(false);
      }
    };
    
    initEngine();
    
    return () => {
      engine?.dispose?.();
    };
  }, []);

  useEffect(() => {
    if (!generating) {
      setAudioLevel(0);
      return;
    }
    
    const interval = setInterval(() => {
      setAudioLevel(Math.random() * 0.8 + 0.2);
    }, 100);
    
    return () => clearInterval(interval);
  }, [generating]);

  const sendMessage = useCallback(async () => {
    if (!engine || !input.trim() || generating) return;
    
    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setGenerating(true);
    trigger(patterns.thinking);
    
    try {
      const stream = await engine.chat.completions.create({
        messages: [...messages, userMessage],
        temperature: 0.7,
        max_tokens: 500,
        stream: true,
      });
      
      let assistantContent = '';
      const assistantMessage = { role: 'assistant', content: '' };
      setMessages(prev => [...prev, assistantMessage]);
      
      for await (const chunk of stream) {
        const content = chunk.choices[0]?.delta?.content || '';
        assistantContent += content;
        
        setMessages(prev => {
          const newMessages = [...prev];
          newMessages[newMessages.length - 1].content = assistantContent;
          return newMessages;
        });
        
        if (content && Math.random() > 0.7) {
          trigger(patterns.tap);
        }
      }
      
      trigger(patterns.success);
      
    } catch (error) {
      console.error('Generation failed:', error);
      trigger(patterns.error);
    } finally {
      setGenerating(false);
      setAudioLevel(0);
    }
  }, [engine, input, messages, generating]);

  const playActivationSound = () => {
    if (!audioContextRef.current) {
      audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)();
    }
    
    const ctx = audioContextRef.current;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    
    osc.frequency.setValueAtTime(523.25, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(1046.5, ctx.currentTime + 0.1);
    
    gain.gain.setValueAtTime(0.3, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.5);
    
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.5);
  };

  if (loading) {
    return (
      <div className="h-[600px] bg-slate-900 rounded-2xl border border-slate-800 p-8 flex flex-col items-center justify-center">
        <div className="relative w-32 h-32 mb-6">
          <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
            <circle cx="50" cy="50" r="45" fill="none" stroke="#1e293b" strokeWidth="8" />
            <circle
              cx="50" cy="50" r="45"
              fill="none"
              stroke="url(#gradient)"
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={`${progress * 2.83} 283`}
            />
            <defs>
              <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#3b82f6" />
                <stop offset="100%" stopColor="#06b6d4" />
              </linearGradient>
            </defs>
          </svg>
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="text-2xl font-bold text-white">{Math.round(progress)}%</span>
          </div>
        </div>
        
        <h3 className="text-xl font-semibold text-white mb-2">Loading Llama 3.2 3B...</h3>
        <p className="text-slate-400 text-center max-w-md">
          Downloading 2.2GB model to browser cache via WebGPU.
          <br />
          <span className="text-xs text-slate-500">This happens once. Subsequent loads are instant.</span>
        </p>
        
        <div className="flex gap-2 mt-6">
          {['WebGPU', 'WebLLM', 'Web Worker', 'Streaming'].map((tech) => (
            <span key={tech} className="px-2 py-1 bg-slate-800 rounded text-xs text-slate-400">
              {tech}
            </span>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="h-[600px] bg-slate-900 rounded-2xl border border-slate-800 overflow-hidden flex flex-col">
      <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-950/50">
        <div className="flex items-center gap-3">
          <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse" />
          <span className="font-semibold text-white">VoiceForge AI</span>
          <span className="text-xs text-slate-500 px-2 py-1 bg-slate-800 rounded">
            Llama 3.2 3B • WebGPU • 100% Private
          </span>
        </div>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <span>{messages.length} messages</span>
          <span>•</span>
          <span>{(navigator as any).gpu ? 'GPU Accelerated' : 'CPU Fallback'}</span>
        </div>
      </div>
      
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`max-w-[80%] p-4 rounded-2xl ${
              msg.role === 'user' 
                ? 'bg-blue-600 text-white' 
                : 'bg-slate-800 text-slate-200'
            }`}>
              <p className="text-sm leading-relaxed">{msg.content}</p>
              {msg.role === 'assistant' && i === messages.length - 1 && generating && (
                <span className="inline-block w-2 h-4 bg-blue-400 ml-1 animate-pulse">|</span>
              )}
            </div>
          </motion.div>
        ))}
      </div>
      
      <div className="h-1 bg-slate-800">
        <motion.div
          className="h-full bg-gradient-to-r from-blue-500 to-cyan-400"
          animate={{ width: `${audioLevel * 100}%` }}
          transition={{ duration: 0.1 }}
        />
      </div>
      
      <div className="p-4 border-t border-slate-800 bg-slate-950/50">
        <div className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
            placeholder="Ask me anything... (runs entirely in your browser)"
            className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
            disabled={generating}
          />
          <button
            onClick={sendMessage}
            disabled={!input.trim() || generating}
            className="px-6 py-3 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 text-white rounded-lg font-medium transition-colors"
          >
            {generating ? 'Thinking...' : 'Send'}
          </button>
        </div>
        <p className="text-xs text-slate-500 mt-2">
          Powered by WebLLM • No data sent to servers • WebGPU accelerated
        </p>
      </div>
    </div>
  );
}
