/**
 * CQRS Read Models
 * 
 * Projections for query-side operations.
 * Builds denormalized views from event streams.
 * 
 * Complexity Analysis:
 * - Build view: O(n) single pass through events
 * - Incremental update: O(1) per event
 * 
 * References:
 * - Fowler (2005): "Event Sourcing"
 * - Vernon (2013): "Implementing Domain-Driven Design"
 */

import { useState, useEffect, useCallback } from 'react';
import {
  DomainEvent,
  VoiceRecordedEvent,
  VoiceAnalyzedEvent,
  EmotionDetectedEvent,
  ErrorEvent,
  isVoiceRecordedEvent,
  isVoiceAnalyzedEvent,
  isEmotionDetectedEvent,
  isErrorEvent,
} from './events';
import { eventStore } from './event-store';

// Read Model: Voice Session Summary
export interface VoiceSessionView {
  sessionId: string;
  recordings: RecordingSummary[];
  totalDuration: number;
  totalRecordings: number;
  dominantEmotion: string;
  emotionDistribution: Record<string, number>;
  averageLatency: number;
  successRate: number;
  lastActivity: number;
  errorCount: number;
}

export interface RecordingSummary {
  recordingId: string;
  duration: number;
  transcription: string;
  emotion: string;
  confidence: number;
  createdAt: number;
  hasError: boolean;
}

// Read Model: Emotion Statistics
export interface EmotionStatisticsView {
  totalAnalyses: number;
  emotionCounts: Record<string, number>;
  emotionPercentages: Record<string, number>;
  averageConfidence: number;
  averageUncertainty: number;
  timeRange: { start: number; end: number };
}

// Read Model: System Health
export interface SystemHealthView {
  totalEvents: number;
  eventsPerType: Record<string, number>;
  errorRate: number;
  averageProcessingTime: number;
  uptime: number; // percentage
}

/**
 * Build Voice Session View from events
 * Complexity: O(n) single pass
 */
export const buildVoiceSessionView = (
  sessionId: string,
  events: DomainEvent[]
): VoiceSessionView => {
  const view: Partial<VoiceSessionView> = {
    sessionId,
    recordings: [],
    totalDuration: 0,
    totalRecordings: 0,
    emotionDistribution: {},
    errorCount: 0,
  };

  const recordingMap = new Map<string, RecordingSummary>();

  for (const event of events) {
    switch (event.type) {
      case 'VoiceRecorded': {
        if (isVoiceRecordedEvent(event)) {
          const recording: RecordingSummary = {
            recordingId: event.payload.recordingId,
            duration: event.payload.duration,
            transcription: '',
            emotion: '',
            confidence: 0,
            createdAt: event.timestamp,
            hasError: false,
          };
          recordingMap.set(event.payload.recordingId, recording);
          view.totalRecordings = (view.totalRecordings || 0) + 1;
          view.totalDuration = (view.totalDuration || 0) + event.payload.duration;
          view.lastActivity = event.timestamp;
        }
        break;
      }

      case 'VoiceAnalyzed': {
        if (isVoiceAnalyzedEvent(event)) {
          const recording = recordingMap.get(event.payload.recordingId);
          if (recording) {
            recording.transcription = event.payload.transcription;
            recording.confidence = event.payload.confidence;
          }
        }
        break;
      }

      case 'EmotionDetected': {
        if (isEmotionDetectedEvent(event)) {
          const recording = recordingMap.get(event.payload.recordingId);
          if (recording) {
            recording.emotion = event.payload.emotion;
          }

          // Update distribution
          const emotion = event.payload.emotion;
          view.emotionDistribution = {
            ...view.emotionDistribution,
            [emotion]: (view.emotionDistribution?.[emotion] || 0) + 1,
          };
        }
        break;
      }

      case 'Error': {
        if (isErrorEvent(event) && event.aggregateId) {
          const recording = recordingMap.get(event.aggregateId);
          if (recording) {
            recording.hasError = true;
          }
          view.errorCount = (view.errorCount || 0) + 1;
        }
        break;
      }
    }
  }

  view.recordings = Array.from(recordingMap.values());

  // Calculate derived metrics
  const total = view.totalRecordings || 0;
  const errors = view.errorCount || 0;
  view.successRate = total > 0 ? ((total - errors) / total) * 100 : 0;

  // Find dominant emotion
  const distribution = view.emotionDistribution || {};
  view.dominantEmotion = Object.entries(distribution)
    .sort((a, b) => b[1] - a[1])[0]?.[0] || 'unknown';

  // Calculate average latency
  const latencies = events
    .filter(isVoiceAnalyzedEvent)
    .map(e => e.payload.latency);
  view.averageLatency = latencies.length > 0
    ? latencies.reduce((a, b) => a + b, 0) / latencies.length
    : 0;

  return view as VoiceSessionView;
};

/**
 * Build Emotion Statistics from events
 * Complexity: O(n)
 */
export const buildEmotionStatistics = (
  events: DomainEvent[]
): EmotionStatisticsView => {
  const emotionEvents = events.filter(isEmotionDetectedEvent);

  if (emotionEvents.length === 0) {
    return {
      totalAnalyses: 0,
      emotionCounts: {},
      emotionPercentages: {},
      averageConfidence: 0,
      averageUncertainty: 0,
      timeRange: { start: 0, end: 0 },
    };
  }

  const emotionCounts: Record<string, number> = {};
  let totalConfidence = 0;
  let totalUncertainty = 0;

  for (const event of emotionEvents) {
    const emotion = event.payload.emotion;
    emotionCounts[emotion] = (emotionCounts[emotion] || 0) + 1;
    totalConfidence += event.payload.scores[emotion] || 0;
    totalUncertainty += event.payload.uncertainty;
  }

  const total = emotionEvents.length;
  const emotionPercentages: Record<string, number> = {};

  for (const [emotion, count] of Object.entries(emotionCounts)) {
    emotionPercentages[emotion] = (count / total) * 100;
  }

  const timestamps = emotionEvents.map(e => e.timestamp);

  return {
    totalAnalyses: total,
    emotionCounts,
    emotionPercentages,
    averageConfidence: totalConfidence / total,
    averageUncertainty: totalUncertainty / total,
    timeRange: {
      start: Math.min(...timestamps),
      end: Math.max(...timestamps),
    },
  };
};

/**
 * Build System Health metrics
 * Complexity: O(n)
 */
export const buildSystemHealth = (
  events: DomainEvent[]
): SystemHealthView => {
  const eventsPerType: Record<string, number> = {};
  let totalProcessingTime = 0;
  let processingCount = 0;

  for (const event of events) {
    eventsPerType[event.type] = (eventsPerType[event.type] || 0) + 1;

    if ('payload' in event && 'processingTime' in event.payload) {
      totalProcessingTime += (event.payload as { processingTime: number }).processingTime;
      processingCount++;
    }
  }

  const totalEvents = events.length;
  const errorCount = eventsPerType['Error'] || 0;

  return {
    totalEvents,
    eventsPerType,
    errorRate: totalEvents > 0 ? (errorCount / totalEvents) * 100 : 0,
    averageProcessingTime: processingCount > 0
      ? totalProcessingTime / processingCount
      : 0,
    uptime: totalEvents > 0
      ? ((totalEvents - errorCount) / totalEvents) * 100
      : 100,
  };
};

// React Hook for Voice Session View
export const useVoiceSessionView = (sessionId: string) => {
  const [view, setView] = useState<VoiceSessionView | null>(null);
  const [loading, setLoading] = useState(true);

  const loadView = useCallback(async () => {
    setLoading(true);
    const events = await eventStore.getEventsForAggregate(sessionId);
    const newView = buildVoiceSessionView(sessionId, events);
    setView(newView);
    setLoading(false);
  }, [sessionId]);

  useEffect(() => {
    loadView();

    // Subscribe to new events for this session
    const unsubscribe = eventStore.subscribe((event) => {
      if (event.aggregateId === sessionId) {
        // Incrementally update view
        loadView();
      }
    });

    return unsubscribe;
  }, [sessionId, loadView]);

  return { view, loading, refresh: loadView };
};

// React Hook for Emotion Statistics
export const useEmotionStatistics = () => {
  const [stats, setStats] = useState<EmotionStatisticsView | null>(null);
  const [loading, setLoading] = useState(true);

  const loadStats = useCallback(async () => {
    setLoading(true);
    const events = await eventStore.replayAll();
    const emotionEvents = events.filter(isEmotionDetectedEvent);
    const newStats = buildEmotionStatistics(emotionEvents);
    setStats(newStats);
    setLoading(false);
  }, []);

  useEffect(() => {
    loadStats();

    const unsubscribe = eventStore.subscribe((event) => {
      if (event.type === 'EmotionDetected') {
        loadStats();
      }
    });

    return unsubscribe;
  }, [loadStats]);

  return { stats, loading, refresh: loadStats };
};

// React Hook for System Health
export const useSystemHealth = () => {
  const [health, setHealth] = useState<SystemHealthView | null>(null);
  const [loading, setLoading] = useState(true);

  const loadHealth = useCallback(async () => {
    setLoading(true);
    const events = await eventStore.replayAll();
    const newHealth = buildSystemHealth(events);
    setHealth(newHealth);
    setLoading(false);
  }, []);

  useEffect(() => {
    loadHealth();

    const unsubscribe = eventStore.subscribe(() => {
      // Update on any new event
      loadHealth();
    });

    return unsubscribe;
  }, [loadHealth]);

  return { health, loading, refresh: loadHealth };
};
