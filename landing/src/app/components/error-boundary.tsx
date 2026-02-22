'use client';

import React, { type ReactNode } from 'react';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
  onError?: (error: Error, errorInfo: React.ErrorInfo) => void;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

/**
 * Class component required for React error boundaries (getDerivedStateFromError / componentDidCatch).
 * Wraps heavy or risky components so one failure doesn't crash the whole app. No features removed.
 */
export class ErrorBoundary extends React.Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo): void {
    this.props.onError?.(error, errorInfo);
  }

  render(): ReactNode {
    if (this.state.hasError && this.state.error) {
      if (this.props.fallback) {
        return this.props.fallback;
      }
      return (
        <div
          className="fixed bottom-4 right-4 z-40 max-w-xs rounded-lg border border-red-500/30 bg-slate-900/95 p-3 font-mono text-xs text-red-200 backdrop-blur"
          role="alert"
        >
          <p className="font-semibold">Something went wrong</p>
          <p className="mt-1 text-slate-400">{this.state.error.message}</p>
        </div>
      );
    }
    return this.props.children;
  }
}
