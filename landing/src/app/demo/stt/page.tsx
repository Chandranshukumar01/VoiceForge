"use client";

import { useState, useRef, useEffect } from "react";
import { Mic, MicOff, Loader2, Volume2, AlertCircle, Clock, ArrowLeft } from "lucide-react";
import Link from "next/link";

export default function STTDemoPage() {
    const [recording, setRecording] = useState(false);
    const [transcript, setTranscript] = useState("");
    const [processing, setProcessing] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [duration, setDuration] = useState(0);
    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const chunksRef = useRef<Blob[]>([]);
    const timerRef = useRef<NodeJS.Timeout | null>(null);

    const startRecording = async () => {
        try {
            setError(null);
            setTranscript("");
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
            mediaRecorderRef.current = mediaRecorder;
            chunksRef.current = [];
            setDuration(0);

            mediaRecorder.ondataavailable = (e) => {
                if (e.data.size > 0) chunksRef.current.push(e.data);
            };

            mediaRecorder.onstop = async () => {
                stream.getTracks().forEach((t) => t.stop());
                if (timerRef.current) clearInterval(timerRef.current);

                const blob = new Blob(chunksRef.current, { type: "audio/webm" });
                await transcribeAudio(blob);
            };

            mediaRecorder.start(250);
            setRecording(true);
            timerRef.current = setInterval(() => setDuration((d) => d + 1), 1000);
        } catch (err) {
            setError("Microphone access denied. Please allow microphone access.");
        }
    };

    const stopRecording = () => {
        if (mediaRecorderRef.current && recording) {
            mediaRecorderRef.current.stop();
            setRecording(false);
        }
    };

    const transcribeAudio = async (blob: Blob) => {
        setProcessing(true);
        try {
            // Try browser-side STT first
            const { BrowserSTT } = await import("@/lib/browser-stt");
            if (BrowserSTT.isSupported()) {
                const stt = new BrowserSTT("tiny");
                await stt.load();
                const result = await stt.transcribe(blob);
                setTranscript(result.text);
                return;
            }
        } catch {
            // Fall back to HF API
        }

        try {
            const formData = new FormData();
            formData.append("file", blob, "recording.webm");
            const res = await fetch("/api/proxy/stt", { method: "POST", body: formData });
            if (!res.ok) throw new Error("Transcription failed");
            const data = await res.json();
            setTranscript(data.text || "No speech detected.");
        } catch (err) {
            setError("Transcription failed. The backend may be offline.");
        } finally {
            setProcessing(false);
        }
    };

    const formatTime = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;

    return (
        <div className="min-h-screen bg-slate-950 text-white flex flex-col items-center justify-center px-4 py-12">
            <div className="w-full max-w-2xl">
                <Link href="/demo" className="inline-flex items-center gap-2 text-slate-400 hover:text-cyan-400 transition-colors mb-8 text-sm">
                    <ArrowLeft className="w-4 h-4" /> Back to Demo
                </Link>

                <h1 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent mb-2">
                    Speech-to-Text
                </h1>
                <p className="text-slate-400 mb-8">Record your voice and watch it transcribed in real time. Powered by Whisper.</p>

                <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-xl text-center space-y-6">
                    {/* Recording button */}
                    <button
                        onClick={recording ? stopRecording : startRecording}
                        disabled={processing}
                        className={`w-24 h-24 rounded-full flex items-center justify-center mx-auto transition-all shadow-2xl ${recording
                                ? "bg-red-600 hover:bg-red-500 shadow-red-900/50 animate-pulse"
                                : processing
                                    ? "bg-slate-700 cursor-not-allowed"
                                    : "bg-gradient-to-br from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 shadow-cyan-900/50"
                            }`}
                    >
                        {processing ? (
                            <Loader2 className="w-8 h-8 animate-spin" />
                        ) : recording ? (
                            <MicOff className="w-8 h-8" />
                        ) : (
                            <Mic className="w-8 h-8" />
                        )}
                    </button>

                    <p className="text-sm text-slate-400">
                        {processing ? "Transcribing..." : recording ? `Recording... ${formatTime(duration)}` : "Tap to start recording"}
                    </p>

                    {/* Transcript output */}
                    {transcript && (
                        <div className="text-left p-4 rounded-xl bg-slate-800/50 border border-slate-700">
                            <div className="flex items-center gap-2 mb-2 text-xs text-slate-500">
                                <Volume2 className="w-3 h-3" /> Transcript
                            </div>
                            <p className="text-slate-200 leading-relaxed">{transcript}</p>
                        </div>
                    )}

                    {error && (
                        <div className="flex items-center gap-2 p-3 rounded-lg bg-red-950/30 border border-red-500/20 text-red-400 text-sm">
                            <AlertCircle className="w-4 h-4 shrink-0" /> {error}
                        </div>
                    )}
                </div>

                <p className="text-xs text-slate-600 text-center mt-4">
                    Audio is processed locally in your browser when possible. No data is stored.
                </p>
            </div>
        </div>
    );
}
