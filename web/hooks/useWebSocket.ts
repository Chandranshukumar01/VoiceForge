"use client";

import { useEffect, useRef, useState, useCallback } from "react";

export type WebSocketStatus = "connecting" | "connected" | "disconnected" | "reconnecting";

export interface VoiceForgeMessage {
  type: "stt_stream" | "tts_stream" | "transcription" | "audio_chunk" | "error" | "ping" | "pong";
  data?: any;
  timestamp?: number;
  latency?: number;
}

interface UseWebSocketOptions {
  url: string;
  onMessage?: (message: VoiceForgeMessage) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
  onError?: (error: Event) => void;
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
  pingInterval?: number;
}

export function useWebSocket({
  url,
  onMessage,
  onConnect,
  onDisconnect,
  onError,
  reconnectInterval = 5000,
  maxReconnectAttempts = 3,
  pingInterval = 30000,
}: UseWebSocketOptions) {
  const [status, setStatus] = useState<WebSocketStatus>("disconnected");
  const [latency, setLatency] = useState<number>(0);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const pingIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const shouldReconnectRef = useRef(true);
  const callbacksRef = useRef({ onMessage, onConnect, onDisconnect, onError });
  const lastPingRef = useRef<number>(0);
  
  // Keep callbacks fresh without triggering reconnects
  useEffect(() => {
    callbacksRef.current = { onMessage, onConnect, onDisconnect, onError };
  }, [onMessage, onConnect, onDisconnect, onError]);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    setStatus("connecting");

    try {
      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        setStatus("connected");
        reconnectAttemptsRef.current = 0;
        shouldReconnectRef.current = true;
        callbacksRef.current.onConnect?.();

        // Start ping interval
        if (pingIntervalRef.current) {
          clearInterval(pingIntervalRef.current);
        }
        pingIntervalRef.current = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            lastPingRef.current = Date.now();
            ws.send(JSON.stringify({ type: "ping", timestamp: lastPingRef.current }));
          }
        }, pingInterval);
      };

      ws.onmessage = (event) => {
        try {
          const message: VoiceForgeMessage = JSON.parse(event.data);
          
          // Calculate latency for pong responses
          if (message.type === "pong" && lastPingRef.current) {
            const roundTrip = Date.now() - lastPingRef.current;
            setLatency(roundTrip);
          }
          
          callbacksRef.current.onMessage?.(message);
        } catch (error) {
          console.error("Failed to parse WebSocket message:", error);
        }
      };

      ws.onclose = () => {
        setStatus("disconnected");
        callbacksRef.current.onDisconnect?.();
        
        // Clear ping interval
        if (pingIntervalRef.current) {
          clearInterval(pingIntervalRef.current);
          pingIntervalRef.current = null;
        }

        // Only reconnect if not intentionally disconnected
        if (shouldReconnectRef.current && reconnectAttemptsRef.current < maxReconnectAttempts) {
          setStatus("reconnecting");
          reconnectAttemptsRef.current++;
          
          // Exponential backoff: 1s, 2s, 4s, 8s, max 30s + random jitter
          const backoffDelay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 30000);
          const jitter = Math.random() * 1000;
          const delay = backoffDelay + jitter;
          
          console.log(`Reconnecting in ${Math.round(delay)}ms (attempt ${reconnectAttemptsRef.current}/${maxReconnectAttempts})`);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            if (shouldReconnectRef.current) {
              connect();
            }
          }, delay);
        }
      };

      ws.onerror = (error) => {
        console.error("WebSocket error:", error);
        callbacksRef.current.onError?.(error);
      };
    } catch (error) {
      console.error("Failed to create WebSocket connection:", error);
      setStatus("disconnected");
    }
  }, [url, reconnectInterval, maxReconnectAttempts, pingInterval]);

  const disconnect = useCallback(() => {
    // Clear reconnection timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    // Clear ping interval
    if (pingIntervalRef.current) {
      clearInterval(pingIntervalRef.current);
      pingIntervalRef.current = null;
    }

    // Close WebSocket
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setStatus("disconnected");
  }, []);

  const sendMessage = useCallback((message: VoiceForgeMessage) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
      return true;
    }
    return false;
  }, []);

  const sendAudioChunk = useCallback((chunk: ArrayBuffer) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(chunk);
      return true;
    }
    return false;
  }, []);

  useEffect(() => {
    // Small delay to let React StrictMode settle
    const timer = setTimeout(() => {
      shouldReconnectRef.current = true;
      connect();
    }, 100);

    return () => {
      shouldReconnectRef.current = false;
      clearTimeout(timer);
      disconnect();
    };
  }, [connect, disconnect]);

  return {
    status,
    latency,
    connect,
    disconnect,
    sendMessage,
    sendAudioChunk,
    isConnected: status === "connected",
  };
}
