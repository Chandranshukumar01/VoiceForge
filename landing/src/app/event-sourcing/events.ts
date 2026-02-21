/**
 * Domain Events for VoiceForge Event Sourcing
 * 
 * Event types representing all significant actions in the voice demo flow.
 * All events are immutable and append-only.
 * 
 * References:
 * - Fowler (2005): "Event Sourcing"
 * - Vernon (2013): "Implementing Domain-Driven Design"
 */

// Base event interface - all events extend this
export interface BaseEvent {
  id: string;              // UUID v4
  type: string;
  timestamp: number;       // performance.now() for precision
  aggregateId: string;     // Recording/session ID
  version: number;         // Event sequence number for ordering
}

// Voice recording started/created
export interface VoiceRecordedEvent extends BaseEvent {
  type: 'VoiceRecorded';
  payload: {
    recordingId: string;
    duration: number;        // milliseconds
    audioBlob: Blob;
    waveformData: number[];  // Normalized amplitude (0-1)
    format: 'webm' | 'mp4' | 'ogg';
    sampleRate: number;
    fileSize: number;        // bytes
  };
}

// Voice analysis completed (STT)
export interface VoiceAnalyzedEvent extends BaseEvent {
  type: 'VoiceAnalyzed';
  payload: {
    recordingId: string;
    transcription: string;
    confidence: number;      // 0-1
    latency: number;         // API round-trip time in ms
    wordCount: number;
    language: string;       // detected language code
    processingTime: number; // server-side processing time
  };
}

// Emotion detection completed
export interface EmotionDetectedEvent extends BaseEvent {
  type: 'EmotionDetected';
  payload: {
    recordingId: string;
    emotion: string;         // Primary emotion label
    scores: Record<string, number>; // All emotion scores (0-1)
    uncertainty: number;     // Bayesian uncertainty (0-1)
    top3: Array<{ emotion: string; score: number }>;
    processingTime: number;
  };
}

// Text-to-speech generation completed
export interface TTSCreatedEvent extends BaseEvent {
  type: 'TTSCreated';
  payload: {
    recordingId: string;
    ttsUrl: string;
    duration: number;        // Audio duration in seconds
    format: string;         // audio format
    fileSize: number;       // bytes
    voiceType: string;      // voice used for TTS
  };
}

// User played back TTS
export interface TTSPlayedEvent extends BaseEvent {
  type: 'TTSPlayed';
  payload: {
    recordingId: string;
    playCount: number;      // incremented each play
    totalDuration: number;   // total time played in ms
  };
}

// User downloaded recording
export interface RecordingDownloadedEvent extends BaseEvent {
  type: 'RecordingDownloaded';
  payload: {
    recordingId: string;
    downloadTime: number;
    fileSize: number;
  };
}

// Error occurred
export interface ErrorEvent extends BaseEvent {
  type: 'Error';
  payload: {
    recordingId?: string;
    errorType: 'network' | 'api' | 'timeout' | 'permission' | 'unknown';
    message: string;
    stack?: string;
    recoverable: boolean;
    context: Record<string, unknown>;
  };
}

// Session started
export interface SessionStartedEvent extends BaseEvent {
  type: 'SessionStarted';
  payload: {
    sessionId: string;
    userAgent: string;
    timestamp: number;
    browserCapabilities: {
      webgpu: boolean;
      webnn: boolean;
      mediaRecorder: boolean;
    };
  };
}

// Session ended
export interface SessionEndedEvent extends BaseEvent {
  type: 'SessionEnded';
  payload: {
    sessionId: string;
    duration: number;        // total session time
    recordingsCount: number;
    errorsCount: number;
  };
}

// Union type of all domain events
export type DomainEvent =
  | VoiceRecordedEvent
  | VoiceAnalyzedEvent
  | EmotionDetectedEvent
  | TTSCreatedEvent
  | TTSPlayedEvent
  | RecordingDownloadedEvent
  | ErrorEvent
  | SessionStartedEvent
  | SessionEndedEvent;

// Event type names for filtering
export const EVENT_TYPES = [
  'VoiceRecorded',
  'VoiceAnalyzed',
  'EmotionDetected',
  'TTSCreated',
  'TTSPlayed',
  'RecordingDownloaded',
  'Error',
  'SessionStarted',
  'SessionEnded',
] as const;

// Type guard functions
export const isVoiceRecordedEvent = (event: DomainEvent): event is VoiceRecordedEvent =>
  event.type === 'VoiceRecorded';

export const isVoiceAnalyzedEvent = (event: DomainEvent): event is VoiceAnalyzedEvent =>
  event.type === 'VoiceAnalyzed';

export const isEmotionDetectedEvent = (event: DomainEvent): event is EmotionDetectedEvent =>
  event.type === 'EmotionDetected';

export const isErrorEvent = (event: DomainEvent): event is ErrorEvent =>
  event.type === 'Error';

// Event factory functions with UUID generation
export const createEventId = (): string => {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};

export const createVoiceRecordedEvent = (
  aggregateId: string,
  payload: VoiceRecordedEvent['payload'],
  version: number
): VoiceRecordedEvent => ({
  id: createEventId(),
  type: 'VoiceRecorded',
  timestamp: performance.now(),
  aggregateId,
  version,
  payload,
});

export const createVoiceAnalyzedEvent = (
  aggregateId: string,
  payload: VoiceAnalyzedEvent['payload'],
  version: number
): VoiceAnalyzedEvent => ({
  id: createEventId(),
  type: 'VoiceAnalyzed',
  timestamp: performance.now(),
  aggregateId,
  version,
  payload,
});

export const createEmotionDetectedEvent = (
  aggregateId: string,
  payload: EmotionDetectedEvent['payload'],
  version: number
): EmotionDetectedEvent => ({
  id: createEventId(),
  type: 'EmotionDetected',
  timestamp: performance.now(),
  aggregateId,
  version,
  payload,
});

export const createErrorEvent = (
  aggregateId: string | undefined,
  payload: ErrorEvent['payload'],
  version: number
): ErrorEvent => ({
  id: createEventId(),
  type: 'Error',
  timestamp: performance.now(),
  aggregateId: aggregateId || 'system',
  version,
  payload,
});
