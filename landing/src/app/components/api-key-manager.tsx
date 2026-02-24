"use client";

import React, { useState, useEffect } from "react";
import { Key, CheckCircle, XCircle, Trash2, Eye, EyeOff, Shield, Plus, Loader2, Server } from "lucide-react";

interface APIKeyInfo {
    provider: string;
    is_configured: boolean;
    masked_key: string | null;
}

export function APIKeyManager() {
    const [keys, setKeys] = useState<APIKeyInfo[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    // Form state
    const [selectedProvider, setSelectedProvider] = useState<string>("");
    const [inputValue, setInputValue] = useState("");
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [showKey, setShowKey] = useState(false);

    const fetchKeys = async () => {
        try {
            setLoading(true);
            setError(null);
            const res = await fetch("/api/v1/settings/api-keys");
            if (!res.ok) throw new Error("Failed to fetch API keys");
            const data = await res.json();
            setKeys(data);
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error loading keys");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchKeys();
    }, []);

    const handleAddKey = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!selectedProvider || !inputValue) return;

        setIsSubmitting(true);
        setError(null);
        try {
            const res = await fetch("/api/v1/settings/api-keys", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    provider: selectedProvider,
                    api_key: inputValue
                })
            });

            if (!res.ok) {
                const data = await res.json();
                throw new Error(data.detail || "Failed to add key");
            }

            setInputValue("");
            setSelectedProvider("");
            await fetchKeys();
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error adding key");
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleRemoveKey = async (provider: string) => {
        if (!confirm(`Are you sure you want to remove the API key for ${provider}?`)) return;

        try {
            const res = await fetch(`/api/v1/settings/api-keys/${provider}`, {
                method: "DELETE"
            });

            if (!res.ok) throw new Error("Failed to remove key");
            await fetchKeys();
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error removing key");
        }
    };

    const unconfiguredProviders = keys.filter(k => !k.is_configured);

    return (
        <div className="w-full max-w-4xl mx-auto p-6 rounded-2xl bg-[#0f172a]/80 backdrop-blur-xl border border-cyan-500/20 shadow-2xl shadow-cyan-900/20 text-slate-200">
            <div className="flex items-center gap-3 mb-6 pb-6 border-b border-slate-700/50">
                <div className="p-3 rounded-xl bg-cyan-950/50 text-cyan-400">
                    <Shield className="w-6 h-6" />
                </div>
                <div>
                    <h2 className="text-2xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
                        Secure API Keys
                    </h2>
                    <p className="text-sm text-slate-400 mt-1">
                        Keys are stored locally encrypted with AES-256 Fernet. None are sent to our servers.
                    </p>
                </div>
            </div>

            {error && (
                <div className="mb-6 p-4 rounded-xl bg-red-950/50 border border-red-500/30 text-red-400 flex items-start gap-3">
                    <XCircle className="w-5 h-5 shrink-0 mt-0.5" />
                    <p className="text-sm">{error}</p>
                </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                {/* Left Column: Form */}
                <div className="md:col-span-1 space-y-4">
                    <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2">
                        <Plus className="w-5 h-5 text-cyan-500" />
                        Add Provider Key
                    </h3>

                    <form onSubmit={handleAddKey} className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-slate-400 mb-1.5">Provider</label>
                            <select
                                value={selectedProvider}
                                onChange={(e) => setSelectedProvider(e.target.value)}
                                className="w-full bg-slate-900/50 border border-slate-700 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 outline-none transition-all appearance-none"
                            >
                                <option value="">Select a provider...</option>
                                {unconfiguredProviders.map(p => (
                                    <option key={p.provider} value={p.provider}>
                                        {p.provider.charAt(0).toUpperCase() + p.provider.slice(1)}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-slate-400 mb-1.5">API Key</label>
                            <div className="relative">
                                <input
                                    type={showKey ? "text" : "password"}
                                    value={inputValue}
                                    onChange={(e) => setInputValue(e.target.value)}
                                    placeholder="Paste your API key here..."
                                    className="w-full bg-slate-900/50 border border-slate-700 rounded-xl px-4 py-2.5 pr-10 text-sm focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 outline-none transition-all font-mono"
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowKey(!showKey)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-cyan-400 transition-colors"
                                >
                                    {showKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                                </button>
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={isSubmitting || !selectedProvider || !inputValue}
                            className="w-full py-2.5 px-4 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium rounded-xl shadow-lg shadow-cyan-900/30 transition-all flex items-center justify-center gap-2"
                        >
                            {isSubmitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Key className="w-4 h-4" />}
                            Save Securely
                        </button>
                    </form>
                </div>

                {/* Right Column: Status List */}
                <div className="md:col-span-2">
                    <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2 mb-4">
                        <Server className="w-5 h-5 text-cyan-500" />
                        Configured Providers
                    </h3>

                    <div className="bg-slate-900/40 rounded-xl border border-slate-800 overflow-hidden">
                        {loading ? (
                            <div className="p-8 flex justify-center items-center text-cyan-500">
                                <Loader2 className="w-6 h-6 animate-spin" />
                            </div>
                        ) : (
                            <ul className="divide-y divide-slate-800">
                                {keys.map((item) => (
                                    <li key={item.provider} className="p-4 flex items-center justify-between hover:bg-slate-800/30 transition-colors">
                                        <div className="flex items-center gap-3">
                                            {item.is_configured ? (
                                                <CheckCircle className="w-5 h-5 text-emerald-500" />
                                            ) : (
                                                <div className="w-5 h-5 rounded-full border-2 border-slate-600 border-dashed" />
                                            )}
                                            <div>
                                                <span className="font-medium text-slate-200 capitalize">{item.provider}</span>
                                                {item.is_configured && (
                                                    <div className="text-xs text-slate-400 font-mono mt-0.5 max-w-[120px] truncate">
                                                        {item.masked_key || "****"}
                                                    </div>
                                                )}
                                            </div>
                                        </div>

                                        {item.is_configured ? (
                                            <button
                                                onClick={() => handleRemoveKey(item.provider)}
                                                className="p-2 text-slate-400 hover:text-red-400 hover:bg-red-950/30 rounded-lg transition-all"
                                                title="Remove Key"
                                            >
                                                <Trash2 className="w-4 h-4" />
                                            </button>
                                        ) : (
                                            <span className="text-xs font-medium text-slate-500 bg-slate-800/50 px-2.5 py-1 rounded-md">
                                                Missing
                                            </span>
                                        )}
                                    </li>
                                ))}
                            </ul>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
