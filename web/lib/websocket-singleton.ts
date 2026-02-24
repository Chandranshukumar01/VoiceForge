"use client";

/**
 * WebSocket Singleton - Survives React StrictMode double-mount
 * Provides a single WebSocket connection shared across components
 */

export type WebSocketStatus = "connecting" | "connected" | "disconnected" | "reconnecting";

export interface VoiceForgeMessage {
  type: "ready" | "progress" | "transcription" | "audio_chunk" | "error" | "ping" | "pong" | "stt_stream" | "tts_stream";
  text?: string;
  stage?: string;
  progress?: number;
  message?: string;
  status?: string;
  timestamp?: number;
  processing_time?: number;
  rtf?: number;
  data?: any;
  latency?: number;
}

type StatusChangeCallback = (status: WebSocketStatus) => void;
type MessageCallback = (message: VoiceForgeMessage) => void;

class WebSocketSingleton {
  private ws: WebSocket | null = null;
  private status: WebSocketStatus = "disconnected";
  private statusCallbacks: Set<StatusChangeCallback> = new Set();
  private messageCallbacks: Set<MessageCallback> = new Set();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectTimeout: NodeJS.Timeout | null = null;
  private pingInterval: NodeJS.Timeout | null = null;
  private lastPingTime = 0;
  private shouldReconnect = true;
  private clientId: string;

  constructor() {
    // Generate a unique client ID
    this.clientId = `client-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }

  private getWebSocketUrl(): string {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    const wsUrl = apiUrl.replace('http://', 'ws://').replace('https://', 'wss://');
    return `${wsUrl}/api/v1/ws/transcription/${this.clientId}`;
  }

  private setStatus(newStatus: WebSocketStatus) {
    if (this.status !== newStatus) {
      this.status = newStatus;
      this.statusCallbacks.forEach(cb => {
        try {
          cb(newStatus);
        } catch (error) {
          console.error("Error in status callback:", error);
        }
      });
    }
  }

  private notifyMessage(message: VoiceForgeMessage) {
    this.messageCallbacks.forEach(cb => {
      try {
        cb(message);
      } catch (error) {
        console.error("Error in message callback:", error);
      }
    });
  }

  connect(): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      console.log("[WebSocket] Already connected");
      return;
    }

    if (this.ws?.readyState === WebSocket.CONNECTING) {
      console.log("[WebSocket] Already connecting...");
      return;
    }

    console.log("[WebSocket] Connecting...");
    this.setStatus("connecting");
    this.shouldReconnect = true;

    try {
      const url = this.getWebSocketUrl();
      this.ws = new WebSocket(url);

      this.ws.onopen = () => {
        console.log("[WebSocket] Connected");
        this.setStatus("connected");
        this.reconnectAttempts = 0;

        // Start ping interval (every 30 seconds)
        if (this.pingInterval) {
          clearInterval(this.pingInterval);
        }
        this.pingInterval = setInterval(() => {
          if (this.ws?.readyState === WebSocket.OPEN) {
            this.lastPingTime = Date.now();
            this.sendMessage({ type: "ping", timestamp: this.lastPingTime });
          }
        }, 30000);
      };

      this.ws.onmessage = (event) => {
        try {
          const data = event.data;
          
          // Handle undefined or empty messages
          if (!data) {
            console.warn("[WebSocket] Received empty message");
            return;
          }

          // Try to parse as JSON
          let message: VoiceForgeMessage;
          try {
            message = JSON.parse(data);
          } catch (parseError) {
            console.warn("[WebSocket] Received non-JSON message:", data);
            // Handle non-JSON messages (like "ready", "pong" strings)
            if (typeof data === 'string') {
              if (data === 'ready' || data.includes('ready')) {
                message = { type: "ready", status: "connected" };
              } else if (data === 'pong' || data.includes('pong')) {
                message = { type: "pong", timestamp: Date.now() };
              } else {
                console.warn("[WebSocket] Received:", data);
                return;
              }
            } else {
              return;
            }
          }

          console.log("[WebSocket] Received:", message.type || "unknown");

          // Calculate latency from pong
          if (message.type === "pong" && this.lastPingTime) {
            const roundTrip = Date.now() - this.lastPingTime;
            message.latency = roundTrip;
          }

          this.notifyMessage(message);
        } catch (error) {
          console.error("[WebSocket] Error processing message:", error);
        }
      };

      this.ws.onclose = () => {
        console.log("[WebSocket] Disconnected");
        this.setStatus("disconnected");

        // Clear ping interval
        if (this.pingInterval) {
          clearInterval(this.pingInterval);
          this.pingInterval = null;
        }

        // Attempt reconnection
        if (this.shouldReconnect && this.reconnectAttempts < this.maxReconnectAttempts) {
          this.setStatus("reconnecting");
          this.reconnectAttempts++;
          
          const backoffDelay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
          const jitter = Math.random() * 1000;
          const delay = backoffDelay + jitter;

          console.log(`[WebSocket] Reconnecting in ${Math.round(delay)}ms (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})`);

          this.reconnectTimeout = setTimeout(() => {
            if (this.shouldReconnect) {
              this.connect();
            }
          }, delay);
        }
      };

      this.ws.onerror = (error) => {
        console.error("[WebSocket] Error:", error);
        this.setStatus("disconnected");
      };
    } catch (error) {
      console.error("[WebSocket] Failed to create connection:", error);
      this.setStatus("disconnected");
    }
  }

  disconnect(): void {
    this.shouldReconnect = false;

    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }

    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = null;
    }

    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }

    this.setStatus("disconnected");
  }

  sendMessage(message: VoiceForgeMessage): boolean {
    if (this.ws?.readyState === WebSocket.OPEN) {
      try {
        this.ws.send(JSON.stringify(message));
        return true;
      } catch (error) {
        console.error("[WebSocket] Failed to send message:", error);
        return false;
      }
    }
    console.warn("[WebSocket] Cannot send message - not connected");
    return false;
  }

  sendAudioChunk(chunk: ArrayBuffer): boolean {
    if (this.ws?.readyState === WebSocket.OPEN) {
      try {
        this.ws.send(chunk);
        return true;
      } catch (error) {
        console.error("[WebSocket] Failed to send audio chunk:", error);
        return false;
      }
    }
    return false;
  }

  onStatusChange(callback: StatusChangeCallback): () => void {
    this.statusCallbacks.add(callback);
    // Immediately call with current status
    callback(this.status);
    return () => {
      this.statusCallbacks.delete(callback);
    };
  }

  onMessage(callback: MessageCallback): () => void {
    this.messageCallbacks.add(callback);
    return () => {
      this.messageCallbacks.delete(callback);
    };
  }

  getStatus(): WebSocketStatus {
    return this.status;
  }

  isConnected(): boolean {
    return this.status === "connected" && this.ws?.readyState === WebSocket.OPEN;
  }
}

// Export singleton instance
export const websocketSingleton = new WebSocketSingleton();

// Auto-connect on module load (will be called when first imported)
if (typeof window !== 'undefined') {
  // Small delay to let React StrictMode settle
  setTimeout(() => {
    websocketSingleton.connect();
  }, 100);
}
