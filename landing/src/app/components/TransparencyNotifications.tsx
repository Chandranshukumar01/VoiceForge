'use client';

import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, WifiOff, CloudOff, Timer, ServerCrash, Key, ShieldAlert, X } from 'lucide-react';

export type NotificationType = 'network' | 'hardware' | 'api' | 'info';

export interface TransparencyNotification {
    id: string;
    type: NotificationType;
    title: string;
    message: string;
    icon?: React.ReactNode;
    actionText?: string;
    onAction?: () => void;
    duration?: number; // 0 for persistent
}

interface TransparencyContextType {
    notify: (notification: Omit<TransparencyNotification, 'id'>) => void;
    remove: (id: string) => void;
}

const TransparencyContext = createContext<TransparencyContextType | undefined>(undefined);

export function TransparencyProvider({ children }: { children: ReactNode }) {
    const [notifications, setNotifications] = useState<TransparencyNotification[]>([]);

    const notify = useCallback((notification: Omit<TransparencyNotification, 'id'>) => {
        const id = Math.random().toString(36).substring(2, 9);
        setNotifications(prev => [...prev, { ...notification, id }]);

        if (notification.duration !== 0) {
            setTimeout(() => {
                setNotifications(prev => prev.filter(n => n.id !== id));
            }, notification.duration || 8000);
        }
    }, []);

    const remove = useCallback((id: string) => {
        setNotifications(prev => prev.filter(n => n.id !== id));
    }, []);

    return (
        <TransparencyContext.Provider value={{ notify, remove }}>
            {children}
            <div className="fixed bottom-6 left-6 z-[100] flex flex-col gap-3 w-[400px] pointer-events-none">
                <AnimatePresence>
                    {notifications.map(n => (
                        <NotificationCard key={n.id} notification={n} onRemove={() => remove(n.id)} />
                    ))}
                </AnimatePresence>
            </div>
        </TransparencyContext.Provider>
    );
}

export function useTransparency() {
    const context = useContext(TransparencyContext);
    if (!context) throw new Error('useTransparency must be used within a TransparencyProvider');
    return context;
}

// Preset Notifications from the Architecture Blueprint
export const TransparentAlerts = {
    offline: {
        type: 'network' as const,
        title: '📶 You are Offline',
        message: 'Internet connection lost. We have automatically switched to your locally cached Browser ML models (Whisper Tiny & WebLLM). Cloud APIs are temporarily disabled.',
        icon: <WifiOff className="w-5 h-5 text-blue-400" />
    },
    cloudAsleep: {
        type: 'network' as const,
        title: '☁️ Cloud Server Asleep',
        message: 'Our free Hugging Face backend is currently waking up or overloaded. This may take up to 60 seconds.',
        icon: <CloudOff className="w-5 h-5 text-yellow-400" />
    },
    timeout: {
        type: 'network' as const,
        title: '⏱️ Operation Timed Out',
        message: 'The generation took longer than 10 seconds, hitting our edge tier limits. Please keep prompts shorter, or switch to Local Architecture.',
        icon: <Timer className="w-5 h-5 text-orange-400" />
    },
    lowVram: {
        type: 'hardware' as const,
        title: '💥 Memory Alert',
        message: 'You attempted to load Fish Speech (requires 24GB VRAM) but only have 8GB. Loading this will crash your system. We have routed you to XTTS v2 instead.',
        icon: <AlertCircle className="w-5 h-5 text-red-400" />
    },
    localOffline: {
        type: 'hardware' as const,
        title: '🔌 Local Server Not Found',
        message: 'You chose Path C (Local), but we cannot reach localhost:8000. Did you forget to run "python main.py" in your terminal?',
        icon: <ServerCrash className="w-5 h-5 text-red-500" />
    },
    rateLimit: {
        type: 'api' as const,
        title: '✋ Free Limit Reached',
        message: 'You have reached the 60 requests/minute limit on our free tier. Please wait 45 seconds, or enter your own Groq/Mistral API key in Settings.',
        duration: 0,
        icon: <ShieldAlert className="w-5 h-5 text-orange-400" />
    },
    apiFallback: {
        type: 'api' as const,
        title: '🛑 Provider Down',
        message: "The assigned API is currently failing. We have automatically fallen back to another configured provider from your Settings to keep your app working.",
        icon: <Key className="w-5 h-5 text-yellow-400" />
    }
};

function NotificationCard({ notification, onRemove }: { notification: TransparencyNotification, onRemove: () => void }) {
    const getColors = (type: NotificationType) => {
        switch (type) {
            case 'network': return 'border-blue-500/50 bg-blue-950/40 text-blue-50';
            case 'hardware': return 'border-red-500/50 bg-red-950/40 text-red-50';
            case 'api': return 'border-orange-500/50 bg-orange-950/40 text-orange-50';
            default: return 'border-slate-500/50 bg-slate-900/80 text-white';
        }
    };

    return (
        <motion.div
            layout
            initial={{ opacity: 0, x: -50, scale: 0.9 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9, transition: { duration: 0.2 } }}
            className={`relative p-4 rounded-xl border backdrop-blur-md shadow-2xl pointer-events-auto ${getColors(notification.type)}`}
        >
            <button
                onClick={onRemove}
                className="absolute top-4 right-4 text-slate-400 hover:text-white transition-colors"
            >
                <X className="w-4 h-4" />
            </button>

            <div className="flex gap-3 items-start pr-6">
                <div className="mt-0.5 shrink-0">
                    {notification.icon || <AlertCircle className="w-5 h-5" />}
                </div>
                <div>
                    <h4 className="font-bold text-sm mb-1">{notification.title}</h4>
                    <p className="text-xs opacity-90 leading-relaxed">
                        {notification.message}
                    </p>

                    {notification.actionText && notification.onAction && (
                        <button
                            onClick={notification.onAction}
                            className="mt-3 px-3 py-1.5 bg-white/10 hover:bg-white/20 rounded text-xs font-medium transition-colors border border-white/10"
                        >
                            {notification.actionText}
                        </button>
                    )}
                </div>
            </div>
        </motion.div>
    );
}
