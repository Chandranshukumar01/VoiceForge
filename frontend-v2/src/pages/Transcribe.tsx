import React, { useState, useRef } from 'react';
import GlassCard from '../components/GlassCard';
import { Upload, Mic, Play, Pause, Square, FileAudio, Trash2 } from 'lucide-react';

const Transcribe: React.FC = () => {
  const [isRecording, setIsRecording] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [transcript, setTranscript] = useState<string>('');
  const [isProcessing, setIsProcessing] = useState(false);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const startTranscription = () => {
    setIsProcessing(true);
    // Simulated transcription stream
    let i = 0;
    const dummyText = "Welcome to VoiceForge. I am now transcribing your audio in real-time using Whisper Large v3 Turbo. This model achieves state-of-the-art accuracy while running entirely on your local machine. No data ever leaves your environment, ensuring 100% privacy and zero latency overhead.";
    const words = dummyText.split(" ");

    const interval = setInterval(() => {
      if (i < words.length) {
        setTranscript(prev => prev + " " + words[i]);
        i++;
      } else {
        clearInterval(interval);
        setIsProcessing(false);
      }
    }, 150);
  };

  return (
    <div className="space-y-8 animate-in slide-in-from-bottom-4 duration-500">
      <header>
        <h1 className="text-3xl font-bold">Transcription Studio</h1>
        <p className="text-slate-400">Transform voice to text with Whisper V3 Turbo efficiency.</p>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="space-y-6">
          <GlassCard className="space-y-4">
            <h3 className="font-semibold text-lg">Input Source</h3>
            <div className="flex flex-col gap-4">
              <button
                onClick={() => setIsRecording(!isRecording)}
                className={`flex items-center justify-center space-x-3 p-4 rounded-xl transition-all ${isRecording ? 'bg-red-500 animate-pulse' : 'bg-slate-800 hover:bg-slate-700'}`}
              >
                {isRecording ? <Square className="w-5 h-5" /> : <Mic className="w-5 h-5 text-lumina-accent" />}
                <span>{isRecording ? 'Stop Recording' : 'Start Microphone'}</span>
              </button>

              <div className="relative">
                <input
                  type="file"
                  onChange={handleFileUpload}
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                  accept="audio/*"
                />
                <div className="flex items-center justify-center space-x-3 p-4 rounded-xl bg-slate-800 border-2 border-dashed border-lumina-border hover:border-lumina-accent transition-all">
                  <Upload className="w-5 h-5 text-slate-400" />
                  <span>{file ? file.name : 'Upload Audio File'}</span>
                </div>
              </div>
            </div>
            {file && (
              <button
                onClick={startTranscription}
                disabled={isProcessing}
                className="w-full py-3 bg-lumina-accent text-slate-900 font-bold rounded-xl hover:shadow-lg hover:shadow-lumina-accent/30 transition-all disabled:opacity-50"
              >
                {isProcessing ? 'Transcribing...' : 'Begin Transcription'}
              </button>
            )}
          </GlassCard>

          <GlassCard className="space-y-4">
            <h3 className="font-semibold text-lg">Engine Settings</h3>
            <div className="space-y-3">
              <div>
                <label className="text-xs text-slate-500 block mb-1 uppercase tracking-wider">Model Variant</label>
                <select className="w-full bg-slate-900/50 border border-lumina-border rounded-lg p-2 text-sm">
                  <option>Whisper Large V3 Turbo (Recommended)</option>
                  <option>Whisper Base (Fastest)</option>
                  <option>Distil-Whisper (Optimized)</option>
                </select>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">VAD Filtering</span>
                <div className="w-10 h-5 bg-lumina-accent rounded-full relative">
                  <div className="absolute right-1 top-1 w-3 h-3 bg-white rounded-full"></div>
                </div>
              </div>
              <div className="flex items-center justify-between text-slate-400">
                <span className="text-sm">Diarization</span>
                <div className="w-10 h-5 bg-slate-700 rounded-full relative">
                  <div className="absolute left-1 top-1 w-3 h-3 bg-white rounded-full"></div>
                </div>
              </div>
            </div>
          </GlassCard>
        </div>

        <div className="lg:col-span-2">
          <GlassCard className="h-full min-h-[500px] flex flex-col space-y-4">
            <div className="flex items-center justify-between pb-4 border-b border-lumina-border">
              <h3 className="font-semibold text-lg flex items-center gap-2">
                <FileAudio className="text-lumina-accent" /> Live Transcript
              </h3>
              <div className="flex gap-2">
                <button className="p-2 hover:bg-slate-800 rounded-lg text-slate-400 hover:text-white transition-colors">
                  <Trash2 className="w-5 h-5" />
                </button>
              </div>
            </div>
            <div className="flex-1 p-4 bg-slate-900/30 rounded-xl font-mono text-sm leading-relaxed overflow-y-auto whitespace-pre-wrap">
              {transcript || (
                <div className="h-full flex items-center justify-center text-slate-600 italic">
                  Transcription results will appear here...
                </div>
              )}
              {isProcessing && <span className="inline-block w-2 h-4 bg-lumina-accent animate-pulse ml-1"></span>}
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
};

export default Transcribe;
