import React, { useState, useEffect, useRef } from 'react';
import GlassCard from '../components/GlassCard';
import { Bot, Send, User, Sparkles, Mic, Volume2 } from 'lucide-react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

const JarvisAgent: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: "Hello! I am Jarvis, your VoiceForge AI Agent. How can I assist you with your audio processing today?" }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = () => {
    if (!input.trim()) return;

    const userMsg: Message = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsTyping(true);

    // Simulate SOTA AI response
    setTimeout(() => {
      const assistantMsg: Message = {
        role: 'assistant',
        content: `I've analyzed your request. Based on the current audio context, I recommend using the ${input.includes('accurate') ? 'High-Precision mode' : 'Real-time pipeline'} for optimal results. Shall I initiate the process?`
      };
      setMessages(prev => [...prev, assistantMsg]);
      setIsTyping(false);
    }, 1000);
  };

  return (
    <div className="h-[calc(100vh-8rem)] flex flex-col space-y-6">
      <header>
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <Bot className="text-lumina-accent" /> Jarvis AI Agent
        </h1>
        <p className="text-slate-400">Natural language command center powered by Llama 3.2.</p>
      </header>

      <GlassCard className="flex-1 flex flex-col p-0 overflow-hidden">
        <div ref={scrollRef} className="flex-1 p-6 overflow-y-auto space-y-6">
          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[80%] flex items-start space-x-3 ${msg.role === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
                <div className={`p-2 rounded-lg ${msg.role === 'user' ? 'bg-lumina-accent/20 text-lumina-accent' : 'bg-slate-800 text-slate-300'}`}>
                  {msg.role === 'user' ? <User className="w-5 h-5" /> : <Bot className="w-5 h-5" />}
                </div>
                <div className={`p-4 rounded-2xl ${msg.role === 'user' ? 'bg-lumina-accent text-slate-900 font-medium' : 'bg-slate-800/50 border border-lumina-border text-slate-200'}`}>
                  {msg.content}
                </div>
              </div>
            </div>
          ))}
          {isTyping && (
            <div className="flex justify-start">
              <div className="bg-slate-800/50 border border-lumina-border p-4 rounded-2xl flex space-x-2">
                <div className="w-2 h-2 bg-slate-500 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-slate-500 rounded-full animate-bounce [animation-delay:-.3s]"></div>
                <div className="w-2 h-2 bg-slate-500 rounded-full animate-bounce [animation-delay:-.5s]"></div>
              </div>
            </div>
          )}
        </div>

        <div className="p-6 bg-slate-900/50 border-t border-lumina-border">
          <div className="flex items-center space-x-4">
            <button className="p-3 bg-slate-800 rounded-xl hover:text-lumina-accent transition-colors">
              <Mic className="w-6 h-6" />
            </button>
            <div className="flex-1 relative">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                placeholder="Ask Jarvis anything..."
                className="w-full bg-slate-800 border border-lumina-border rounded-xl py-3 px-4 pr-12 focus:outline-none focus:ring-2 focus:ring-lumina-accent"
              />
              <button
                onClick={handleSend}
                className="absolute right-2 top-2 p-2 text-lumina-accent hover:text-white transition-colors"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </GlassCard>
    </div>
  );
};

export default JarvisAgent;
