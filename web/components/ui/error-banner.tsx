"use client";

import { AlertCircle, X } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";

interface ErrorBannerProps {
  error: string | Error | null;
  onDismiss?: () => void;
  showTechnicalDetails?: boolean;
}

export function ErrorBanner({ error, onDismiss, showTechnicalDetails = false }: ErrorBannerProps) {
  const [showDetails, setShowDetails] = useState(showTechnicalDetails);
  
  if (!error) return null;
  
  const errorMessage = error instanceof Error ? error.message : error;
  const errorStack = error instanceof Error ? error.stack : undefined;
  
  // Extract user-friendly message from technical errors
  const getUserFriendlyMessage = (msg: string): string => {
    if (msg.includes("coroutine")) {
      return "Processing error occurred. Please try again.";
    }
    if (msg.includes("NVML") || msg.includes("GPU")) {
      return "GPU monitoring unavailable. System will continue without GPU metrics.";
    }
    if (msg.includes("WebSocket") || msg.includes("connection")) {
      return "Connection error. Please check your network and try again.";
    }
    return msg;
  };
  
  const friendlyMessage = getUserFriendlyMessage(errorMessage);
  const isTechnicalError = errorMessage !== friendlyMessage || errorStack;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -10 }}
        className="glass-panel p-4 border border-red-500/30 bg-red-500/10 rounded-lg"
      >
        <div className="flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-red-300 mb-1">
              {friendlyMessage}
            </p>
            {isTechnicalError && (
              <button
                onClick={() => setShowDetails(!showDetails)}
                className="text-xs text-red-400/70 hover:text-red-400 transition-colors"
              >
                {showDetails ? "Hide" : "Show"} technical details
              </button>
            )}
            {showDetails && errorStack && (
              <motion.pre
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                className="mt-2 text-xs text-red-400/60 bg-black/20 p-2 rounded overflow-x-auto font-mono"
              >
                {errorMessage}
                {errorStack && `\n\n${errorStack}`}
              </motion.pre>
            )}
          </div>
          {onDismiss && (
            <button
              onClick={onDismiss}
              className="text-red-400/70 hover:text-red-400 transition-colors flex-shrink-0"
              aria-label="Dismiss error"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>
      </motion.div>
    </AnimatePresence>
  );
}
