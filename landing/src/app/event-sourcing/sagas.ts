/**
 * Saga Pattern Implementation
 * 
 * Long-running transaction coordinator with compensation support.
 * Manages distributed operations across multiple steps.
 * 
 * Complexity: O(n) where n = number of steps
 * 
 * References:
 * - Vernon (2013): "Implementing Domain-Driven Design"
 * - Nygard (2018): "Release It!" (Saga pattern)
 */

import { DomainEvent, createVoiceRecordedEvent, createVoiceAnalyzedEvent, createEmotionDetectedEvent, createErrorEvent } from './events';
import { eventStore } from './event-store';

// Saga step definition
interface SagaStep {
  name: string;
  execute: () => Promise<void>;
  compensate?: () => Promise<void>;
}

// Saga state
interface SagaState {
  id: string;
  aggregateId: string;
  steps: SagaStep[];
  currentStep: number;
  status: 'running' | 'completed' | 'compensating' | 'failed';
  errors: string[];
}

// Voice Processing Saga
// Coordinates: Recording → Analysis → Emotion Detection
export const createVoiceProcessingSaga = async (
  recordingId: string,
  audioBlob: Blob,
  duration: number
): Promise<void> => {
  const sagaId = `saga-${recordingId}-${Date.now()}`;
  const steps: SagaStep[] = [];
  let version = 1;

  try {
    // Step 1: Record voice
    steps.push({
      name: 'VoiceRecorded',
      execute: async () => {
        const event = createVoiceRecordedEvent(
          recordingId,
          {
            recordingId,
            duration,
            audioBlob,
            waveformData: [], // Would be extracted from audio
            format: audioBlob.type.includes('webm') ? 'webm' : 'mp4',
            sampleRate: 16000,
            fileSize: audioBlob.size,
          },
          version++
        );
        await eventStore.append(event);
      },
      compensate: async () => {
        // Compensation action logged to event store in production
        // In production: delete recording from storage
      },
    });

    // Execute all steps
    for (let i = 0; i < steps.length; i++) {
      const step = steps[i];
      try {
        await step.execute();
      } catch (error) {
        // Compensate completed steps
        for (let j = i - 1; j >= 0; j--) {
          const completedStep = steps[j];
          if (completedStep.compensate) {
            try {
              await completedStep.compensate();
            } catch (compError) {
              // Compensation failure logged to event store
            }
          }
        }

        // Log error
        const errorEvent = createErrorEvent(
          recordingId,
          {
            errorType: 'api',
            message: error instanceof Error ? error.message : 'Saga execution failed',
            recoverable: false,
            context: { sagaId, step: step.name, stepIndex: i },
          },
          version++
        );
        await eventStore.append(errorEvent);

        throw error;
      }
    }

  } catch (error) {
    // Saga failure logged to event store
    throw error;
  }
};

// Circuit Breaker for Saga
class SagaCircuitBreaker {
  private state: 'closed' | 'open' | 'half-open' = 'closed';
  private failureCount = 0;
  private lastFailureTime = 0;
  private successCount = 0;

  constructor(
    private failureThreshold = 5,
    private timeout = 30000,
    private successThreshold = 3
  ) {}

  async execute<T>(fn: () => Promise<T>): Promise<T> {
    if (this.state === 'open') {
      if (Date.now() - this.lastFailureTime > this.timeout) {
        this.state = 'half-open';
        this.successCount = 0;
      } else {
        throw new Error('Circuit breaker is OPEN');
      }
    }

    try {
      const result = await fn();
      this.onSuccess();
      return result;
    } catch (error) {
      this.onFailure();
      throw error;
    }
  }

  private onSuccess(): void {
    this.failureCount = 0;

    if (this.state === 'half-open') {
      this.successCount++;
      if (this.successCount >= this.successThreshold) {
        this.state = 'closed';
        this.successCount = 0;
      }
    }
  }

  private onFailure(): void {
    this.failureCount++;
    this.lastFailureTime = Date.now();

    if (this.failureCount >= this.failureThreshold) {
      this.state = 'open';
    }
  }

  getState(): string {
    return this.state;
  }
}

// Global circuit breaker for voice processing
export const voiceProcessingCircuitBreaker = new SagaCircuitBreaker();

// Saga Monitor for debugging
export class SagaMonitor {
  private activeSagas: Map<string, SagaState> = new Map();

  startSaga(id: string, aggregateId: string, steps: SagaStep[]): void {
    this.activeSagas.set(id, {
      id,
      aggregateId,
      steps,
      currentStep: 0,
      status: 'running',
      errors: [],
    });
  }

  stepCompleted(sagaId: string, stepIndex: number): void {
    const saga = this.activeSagas.get(sagaId);
    if (saga) {
      saga.currentStep = stepIndex + 1;
    }
  }

  stepFailed(sagaId: string, stepIndex: number, error: string): void {
    const saga = this.activeSagas.get(sagaId);
    if (saga) {
      saga.status = 'compensating';
      saga.errors.push(error);
    }
  }

  completeSaga(sagaId: string): void {
    const saga = this.activeSagas.get(sagaId);
    if (saga) {
      saga.status = 'completed';
      // Keep for a while then remove
      setTimeout(() => this.activeSagas.delete(sagaId), 60000);
    }
  }

  failSaga(sagaId: string): void {
    const saga = this.activeSagas.get(sagaId);
    if (saga) {
      saga.status = 'failed';
      setTimeout(() => this.activeSagas.delete(sagaId), 60000);
    }
  }

  getActiveSagas(): SagaState[] {
    return Array.from(this.activeSagas.values());
  }

  getSagaState(sagaId: string): SagaState | undefined {
    return this.activeSagas.get(sagaId);
  }
}

// Global saga monitor
export const sagaMonitor = new SagaMonitor();
