/**
 * Event Store
 * 
 * IndexedDB-based append-only event store with CQRS support.
 * 
 * Complexity Analysis:
 * - Append: O(1) amortized
 * - Get by aggregate: O(n) where n = events for aggregate
 * - Replay all: O(N) where N = total events
 * 
 * References:
 * - Fowler (2005): "Event Sourcing"
 * - Vernon (2013): "Implementing Domain-Driven Design"
 */

import { DomainEvent, BaseEvent } from './events';

const DB_NAME = 'VoiceForgeEventStore';
const DB_VERSION = 1;
const STORE_NAME = 'events';

class EventStore {
  private db: IDBDatabase | null = null;
  private listeners: Set<(event: DomainEvent) => void> = new Set();

  async init(): Promise<void> {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open(DB_NAME, DB_VERSION);

      request.onerror = () => reject(request.error);
      request.onsuccess = () => {
        this.db = request.result;
        resolve();
      };

      request.onupgradeneeded = (event) => {
        const db = (event.target as IDBOpenDBRequest).result;
        
        // Events store with indexes
        if (!db.objectStoreNames.contains(STORE_NAME)) {
          const store = db.createObjectStore(STORE_NAME, { keyPath: 'id' });
          store.createIndex('aggregateId', 'aggregateId', { unique: false });
          store.createIndex('timestamp', 'timestamp', { unique: false });
          store.createIndex('type', 'type', { unique: false });
        }
      };
    });
  }

  /**
   * Append event to store
   * Complexity: O(1) amortized
   */
  async append(event: DomainEvent): Promise<void> {
    if (!this.db) await this.init();
    if (!this.db) throw new Error('Database not initialized');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction([STORE_NAME], 'readwrite');
      const store = transaction.objectStore(STORE_NAME);
      const request = store.add(event);

      request.onsuccess = () => {
        this.notifyListeners(event);
        resolve();
      };
      request.onerror = () => reject(request.error);
    });
  }

  /**
   * Get all events for a specific aggregate (recording/session)
   * Complexity: O(n) where n = events for aggregate
   */
  async getEventsForAggregate(aggregateId: string): Promise<DomainEvent[]> {
    if (!this.db) await this.init();
    if (!this.db) throw new Error('Database not initialized');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction([STORE_NAME], 'readonly');
      const store = transaction.objectStore(STORE_NAME);
      const index = store.index('aggregateId');
      const request = index.getAll(aggregateId);

      request.onsuccess = () => {
        const events = request.result as DomainEvent[];
        // Sort by version for proper ordering
        events.sort((a, b) => a.version - b.version);
        resolve(events);
      };
      request.onerror = () => reject(request.error);
    });
  }

  /**
   * Get events by type
   * Complexity: O(n) where n = events of type
   */
  async getEventsByType(type: string): Promise<DomainEvent[]> {
    if (!this.db) await this.init();
    if (!this.db) throw new Error('Database not initialized');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction([STORE_NAME], 'readonly');
      const store = transaction.objectStore(STORE_NAME);
      const index = store.index('type');
      const request = index.getAll(type);

      request.onsuccess = () => {
        const events = request.result as DomainEvent[];
        events.sort((a, b) => a.timestamp - b.timestamp);
        resolve(events);
      };
      request.onerror = () => reject(request.error);
    });
  }

  /**
   * Replay all events in chronological order
   * Complexity: O(N) where N = total events
   */
  async replayAll(): Promise<DomainEvent[]> {
    if (!this.db) await this.init();
    if (!this.db) throw new Error('Database not initialized');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction([STORE_NAME], 'readonly');
      const store = transaction.objectStore(STORE_NAME);
      const request = store.getAll();

      request.onsuccess = () => {
        const events = request.result as DomainEvent[];
        // Sort by timestamp for chronological order
        events.sort((a, b) => a.timestamp - b.timestamp);
        resolve(events);
      };
      request.onerror = () => reject(request.error);
    });
  }

  /**
   * Get event count for statistics
   * Complexity: O(1) with IndexedDB count API
   */
  async getEventCount(): Promise<number> {
    if (!this.db) await this.init();
    if (!this.db) throw new Error('Database not initialized');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction([STORE_NAME], 'readonly');
      const store = transaction.objectStore(STORE_NAME);
      const request = store.count();

      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  }

  /**
   * Clear all events (use with caution - for testing only)
   */
  async clear(): Promise<void> {
    if (!this.db) await this.init();
    if (!this.db) throw new Error('Database not initialized');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction([STORE_NAME], 'readwrite');
      const store = transaction.objectStore(STORE_NAME);
      const request = store.clear();

      request.onsuccess = () => resolve();
      request.onerror = () => reject(request.error);
    });
  }

  /**
   * Subscribe to new events (for real-time projections)
   */
  subscribe(callback: (event: DomainEvent) => void): () => void {
    this.listeners.add(callback);
    return () => this.listeners.delete(callback);
  }

  private notifyListeners(event: DomainEvent): void {
    this.listeners.forEach(cb => cb(event));
  }
}

// Singleton instance
export const eventStore = new EventStore();

// React Hook for using event store
export const useEventStore = () => {
  return {
    append: (event: DomainEvent) => eventStore.append(event),
    getEventsForAggregate: (aggregateId: string) => eventStore.getEventsForAggregate(aggregateId),
    getEventsByType: (type: string) => eventStore.getEventsByType(type),
    replayAll: () => eventStore.replayAll(),
    getEventCount: () => eventStore.getEventCount(),
    subscribe: (callback: (event: DomainEvent) => void) => eventStore.subscribe(callback),
  };
};
