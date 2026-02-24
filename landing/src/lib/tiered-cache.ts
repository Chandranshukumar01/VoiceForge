/**
 * 5-Layer TieredCache
 * Memory → localStorage → IndexedDB → OPFS → Vercel KV
 * Each layer has different capacity, speed, and persistence characteristics.
 */

interface CacheEntry<T> {
    value: T;
    expiresAt: number; // Unix timestamp ms
    createdAt: number;
}

export class TieredCache {
    private l1: Map<string, CacheEntry<any>> = new Map(); // Memory (~50MB)
    private dbName = "voiceforge-cache";
    private storeName = "cache-store";
    private kvEndpoint: string;

    constructor(kvEndpoint = "/api/cache-result") {
        this.kvEndpoint = kvEndpoint;
    }

    // ── L1: In-Memory (fastest, volatile) ────────────────────────────

    private l1Get<T>(key: string): T | null {
        const entry = this.l1.get(key);
        if (!entry) return null;
        if (Date.now() > entry.expiresAt) {
            this.l1.delete(key);
            return null;
        }
        return entry.value;
    }

    private l1Set<T>(key: string, value: T, ttlMs: number) {
        // Evict if too many entries (LRU approximation)
        if (this.l1.size > 1000) {
            const oldest = this.l1.keys().next().value;
            if (oldest) this.l1.delete(oldest);
        }
        this.l1.set(key, {
            value,
            expiresAt: Date.now() + ttlMs,
            createdAt: Date.now(),
        });
    }

    // ── L2: localStorage (fast, 5-10MB, persists across tabs) ────────

    private l2Get<T>(key: string): T | null {
        try {
            const raw = localStorage.getItem(`vf:${key}`);
            if (!raw) return null;
            const entry: CacheEntry<T> = JSON.parse(raw);
            if (Date.now() > entry.expiresAt) {
                localStorage.removeItem(`vf:${key}`);
                return null;
            }
            return entry.value;
        } catch {
            return null;
        }
    }

    private l2Set<T>(key: string, value: T, ttlMs: number) {
        try {
            const entry: CacheEntry<T> = {
                value,
                expiresAt: Date.now() + ttlMs,
                createdAt: Date.now(),
            };
            localStorage.setItem(`vf:${key}`, JSON.stringify(entry));
        } catch {
            // localStorage full — silently skip
        }
    }

    // ── L3: IndexedDB (larger, ~50-250MB, async) ─────────────────────

    private async getDB(): Promise<IDBDatabase> {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open(this.dbName, 1);
            request.onupgradeneeded = () => {
                request.result.createObjectStore(this.storeName);
            };
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    private async l3Get<T>(key: string): Promise<T | null> {
        try {
            const db = await this.getDB();
            return new Promise((resolve) => {
                const tx = db.transaction(this.storeName, "readonly");
                const store = tx.objectStore(this.storeName);
                const req = store.get(key);
                req.onsuccess = () => {
                    const entry = req.result as CacheEntry<T> | undefined;
                    if (!entry || Date.now() > entry.expiresAt) {
                        resolve(null);
                    } else {
                        resolve(entry.value);
                    }
                };
                req.onerror = () => resolve(null);
            });
        } catch {
            return null;
        }
    }

    private async l3Set<T>(key: string, value: T, ttlMs: number) {
        try {
            const db = await this.getDB();
            const tx = db.transaction(this.storeName, "readwrite");
            const store = tx.objectStore(this.storeName);
            store.put(
                { value, expiresAt: Date.now() + ttlMs, createdAt: Date.now() },
                key
            );
        } catch {
            // silently skip
        }
    }

    // ── L4: OPFS (Origin Private File System — 100MB+, for models) ──

    private async l4Get(key: string): Promise<ArrayBuffer | null> {
        try {
            if (!("storage" in navigator && "getDirectory" in navigator.storage)) return null;
            const root = await navigator.storage.getDirectory();
            const fileHandle = await root.getFileHandle(`vf-${key}`, { create: false });
            const file = await fileHandle.getFile();
            return file.arrayBuffer();
        } catch {
            return null;
        }
    }

    private async l4Set(key: string, data: ArrayBuffer) {
        try {
            if (!("storage" in navigator && "getDirectory" in navigator.storage)) return;
            const root = await navigator.storage.getDirectory();
            const fileHandle = await root.getFileHandle(`vf-${key}`, { create: true });
            const writable = await (fileHandle as any).createWritable();
            await writable.write(data);
            await writable.close();
        } catch {
            // silently skip
        }
    }

    // ── L5: Vercel KV (edge, shared across users, slowest) ──────────

    private async l5Get<T>(key: string): Promise<T | null> {
        try {
            const res = await fetch(`${this.kvEndpoint}?key=${encodeURIComponent(key)}`);
            if (!res.ok) return null;
            const data = await res.json();
            return data.value ?? null;
        } catch {
            return null;
        }
    }

    private async l5Set<T>(key: string, value: T, ttlMs: number) {
        try {
            await fetch(this.kvEndpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ key, value, ttlMs }),
            });
        } catch {
            // silently skip
        }
    }

    // ── Public API ───────────────────────────────────────────────────

    /**
     * Get a value, checking all 5 layers in order.
     * Promotes found values to faster layers for next access.
     */
    async get<T>(key: string): Promise<T | null> {
        // L1: Memory
        const l1 = this.l1Get<T>(key);
        if (l1 !== null) return l1;

        // L2: localStorage
        const l2 = this.l2Get<T>(key);
        if (l2 !== null) {
            this.l1Set(key, l2, 5 * 60 * 1000); // Promote to L1
            return l2;
        }

        // L3: IndexedDB
        const l3 = await this.l3Get<T>(key);
        if (l3 !== null) {
            this.l1Set(key, l3, 5 * 60 * 1000);
            this.l2Set(key, l3, 30 * 60 * 1000);
            return l3;
        }

        // L5: Vercel KV (skip L4 for JSON — L4 is for binary/models)
        const l5 = await this.l5Get<T>(key);
        if (l5 !== null) {
            this.l1Set(key, l5, 5 * 60 * 1000);
            this.l2Set(key, l5, 30 * 60 * 1000);
            await this.l3Set(key, l5, 24 * 60 * 60 * 1000);
            return l5;
        }

        return null;
    }

    /**
     * Set a value across all applicable layers.
     * @param ttlMs Time-to-live in milliseconds (default 1 hour)
     */
    async set<T>(key: string, value: T, ttlMs = 3600000): Promise<void> {
        this.l1Set(key, value, Math.min(ttlMs, 5 * 60 * 1000));
        this.l2Set(key, value, Math.min(ttlMs, 30 * 60 * 1000));
        await this.l3Set(key, value, ttlMs);
        // L5 write-through for shared data
        await this.l5Set(key, value, ttlMs);
    }

    /**
     * Store binary data (models, audio) in OPFS (L4).
     */
    async setModel(key: string, data: ArrayBuffer): Promise<void> {
        await this.l4Set(key, data);
    }

    /**
     * Retrieve binary data from OPFS (L4).
     */
    async getModel(key: string): Promise<ArrayBuffer | null> {
        return this.l4Get(key);
    }

    /**
     * Clear all cache layers.
     */
    async clear(): Promise<void> {
        this.l1.clear();

        // L2
        const l2Keys = Object.keys(localStorage).filter((k) => k.startsWith("vf:"));
        l2Keys.forEach((k) => localStorage.removeItem(k));

        // L3
        try {
            const db = await this.getDB();
            const tx = db.transaction(this.storeName, "readwrite");
            tx.objectStore(this.storeName).clear();
        } catch { }
    }
}
