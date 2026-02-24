"use client";

import { motion } from "framer-motion";
import { Check, X, Crown, Zap, DollarSign, Shield, Cpu } from "lucide-react";

interface CompetitorRow {
    feature: string;
    voiceforge: string | boolean;
    deepgram: string | boolean;
    elevenlabs: string | boolean;
    openai: string | boolean;
}

const COMPARISON_DATA: CompetitorRow[] = [
    { feature: "Pricing", voiceforge: "Free forever", deepgram: "$0.0043/min", elevenlabs: "$0.30/1K chars", openai: "$0.006/min" },
    { feature: "Local/Offline", voiceforge: true, deepgram: false, elevenlabs: false, openai: false },
    { feature: "Voice Cloning", voiceforge: true, deepgram: false, elevenlabs: true, openai: false },
    { feature: "Real-time STT", voiceforge: true, deepgram: true, elevenlabs: false, openai: true },
    { feature: "Browser ML", voiceforge: true, deepgram: false, elevenlabs: false, openai: false },
    { feature: "Open Source", voiceforge: true, deepgram: false, elevenlabs: false, openai: false },
    { feature: "GDPR Ready", voiceforge: true, deepgram: true, elevenlabs: true, openai: true },
    { feature: "Privacy (Local)", voiceforge: true, deepgram: false, elevenlabs: false, openai: false },
    { feature: "Emotion Detection", voiceforge: true, deepgram: false, elevenlabs: false, openai: false },
    { feature: "Vendor Lock-in", voiceforge: "None", deepgram: "High", elevenlabs: "High", openai: "High" },
];

function CellValue({ value }: { value: string | boolean }) {
    if (typeof value === "boolean") {
        return value ? (
            <Check className="w-5 h-5 text-emerald-400 mx-auto" />
        ) : (
            <X className="w-5 h-5 text-red-400/60 mx-auto" />
        );
    }
    return <span className="text-sm">{value}</span>;
}

export default function CompetitorComparison() {
    return (
        <section className="py-20 px-4" id="comparison">
            <div className="max-w-6xl mx-auto">
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    className="text-center mb-12"
                >
                    <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
                        How VoiceForge <span className="bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">Compares</span>
                    </h2>
                    <p className="text-slate-400 max-w-2xl mx-auto">
                        The only voice AI platform that runs entirely on your hardware. Zero API costs. Zero vendor lock-in.
                    </p>
                </motion.div>

                <motion.div
                    initial={{ opacity: 0, y: 30 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    transition={{ delay: 0.2 }}
                    className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-xl"
                >
                    <table className="w-full text-left">
                        <thead>
                            <tr className="border-b border-slate-800">
                                <th className="p-4 text-sm font-medium text-slate-400 min-w-[160px]">Feature</th>
                                <th className="p-4 text-center min-w-[140px]">
                                    <div className="flex items-center justify-center gap-1.5">
                                        <Crown className="w-4 h-4 text-amber-400" />
                                        <span className="font-bold text-white">VoiceForge</span>
                                    </div>
                                    <div className="text-xs text-cyan-400 mt-0.5">Free & Local</div>
                                </th>
                                <th className="p-4 text-center min-w-[120px]">
                                    <span className="font-medium text-slate-300">Deepgram</span>
                                    <div className="text-xs text-slate-500 mt-0.5">Cloud API</div>
                                </th>
                                <th className="p-4 text-center min-w-[120px]">
                                    <span className="font-medium text-slate-300">ElevenLabs</span>
                                    <div className="text-xs text-slate-500 mt-0.5">Cloud API</div>
                                </th>
                                <th className="p-4 text-center min-w-[120px]">
                                    <span className="font-medium text-slate-300">OpenAI</span>
                                    <div className="text-xs text-slate-500 mt-0.5">Cloud API</div>
                                </th>
                            </tr>
                        </thead>
                        <tbody>
                            {COMPARISON_DATA.map((row, i) => (
                                <tr key={row.feature} className={`border-b border-slate-800/50 ${i % 2 === 0 ? "bg-slate-900/30" : ""}`}>
                                    <td className="p-4 text-sm font-medium text-slate-300">{row.feature}</td>
                                    <td className="p-4 text-center font-medium text-emerald-400">
                                        <CellValue value={row.voiceforge} />
                                    </td>
                                    <td className="p-4 text-center text-slate-400">
                                        <CellValue value={row.deepgram} />
                                    </td>
                                    <td className="p-4 text-center text-slate-400">
                                        <CellValue value={row.elevenlabs} />
                                    </td>
                                    <td className="p-4 text-center text-slate-400">
                                        <CellValue value={row.openai} />
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </motion.div>

                <motion.div
                    initial={{ opacity: 0 }}
                    whileInView={{ opacity: 1 }}
                    viewport={{ once: true }}
                    transition={{ delay: 0.4 }}
                    className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-8"
                >
                    {[
                        { icon: DollarSign, color: "emerald", title: "$0 Forever", desc: "Your GPU does the work. No metered billing." },
                        { icon: Shield, color: "cyan", title: "100% Private", desc: "Audio never leaves your machine unless you choose." },
                        { icon: Cpu, color: "purple", title: "Open Source", desc: "Full code access. No vendor lock-in. MIT license." },
                    ].map((item) => (
                        <div key={item.title} className="p-4 rounded-xl bg-slate-900/40 border border-slate-800/50 text-center">
                            <item.icon className={`w-6 h-6 text-${item.color}-400 mx-auto mb-2`} />
                            <h4 className="font-semibold text-white text-sm">{item.title}</h4>
                            <p className="text-xs text-slate-500 mt-1">{item.desc}</p>
                        </div>
                    ))}
                </motion.div>
            </div>
        </section>
    );
}
