/**
 * VoiceForge Service Worker
 * - Offline STT fallback (serves cached Whisper model)
 * - Background sync for transcripts
 * - Cache-first strategy for static assets
 * - Model file caching via Cache API
 */

/// <reference lib="webworker" />

const SW_VERSION = "1.0.0";
const STATIC_CACHE = `vf-static-v${SW_VERSION}`;
const MODEL_CACHE = "vf-models-v1";
const API_CACHE = "vf-api-v1";

// Static assets to pre-cache
const PRECACHE_URLS = [
    "/",
    "/demo",
    "/offline",
];

// Install: pre-cache static assets
self.addEventListener("install", (event: any) => {
    event.waitUntil(
        caches.open(STATIC_CACHE).then((cache) => {
            return cache.addAll(PRECACHE_URLS).catch(() => {
                // Some URLs may not exist yet, that's OK
            });
        })
    );
    (self as any).skipWaiting();
});

// Activate: clean up old caches
self.addEventListener("activate", (event: any) => {
    event.waitUntil(
        caches.keys().then((keys) => {
            return Promise.all(
                keys
                    .filter((key) => key.startsWith("vf-static-") && key !== STATIC_CACHE)
                    .map((key) => caches.delete(key))
            );
        })
    );
    (self as any).clients.claim();
});

// Fetch: smart caching strategy
self.addEventListener("fetch", (event: any) => {
    const url = new URL(event.request.url);

    // 1. Model files → Cache-first (they're big and don't change)
    if (url.pathname.includes("/models/") || url.pathname.endsWith(".onnx") || url.pathname.endsWith(".bin")) {
        event.respondWith(
            caches.open(MODEL_CACHE).then((cache) => {
                return cache.match(event.request).then((cached) => {
                    if (cached) return cached;
                    return fetch(event.request).then((response) => {
                        if (response.ok) {
                            cache.put(event.request, response.clone());
                        }
                        return response;
                    });
                });
            })
        );
        return;
    }

    // 2. API responses → Network-first with cache fallback
    if (url.pathname.startsWith("/api/")) {
        event.respondWith(
            fetch(event.request)
                .then((response) => {
                    if (response.ok && event.request.method === "GET") {
                        const clone = response.clone();
                        caches.open(API_CACHE).then((cache) => cache.put(event.request, clone));
                    }
                    return response;
                })
                .catch(() => caches.match(event.request))
        );
        return;
    }

    // 3. Static assets → Stale-while-revalidate
    if (url.origin === self.location.origin) {
        event.respondWith(
            caches.match(event.request).then((cached) => {
                const networkFetch = fetch(event.request).then((response) => {
                    if (response.ok) {
                        const clone = response.clone();
                        caches.open(STATIC_CACHE).then((cache) => cache.put(event.request, clone));
                    }
                    return response;
                });
                return cached || networkFetch;
            })
        );
        return;
    }
});

// Background Sync: retry failed transcript uploads
self.addEventListener("sync", (event: any) => {
    if (event.tag === "sync-transcripts") {
        event.waitUntil(syncTranscripts());
    }
});

async function syncTranscripts() {
    try {
        // Open IndexedDB to get pending transcripts
        const db = await openDB("voiceforge-sync", 1);
        const tx = db.transaction("pending-uploads", "readwrite");
        const store = tx.objectStore("pending-uploads");
        const pending = await getAllFromStore(store);

        for (const item of pending) {
            try {
                const res = await fetch("/api/v1/transcripts", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(item.data),
                });
                if (res.ok) {
                    store.delete(item.id);
                }
            } catch {
                // Will retry on next sync
            }
        }
    } catch (err) {
        console.error("[SW] Sync failed:", err);
    }
}

function openDB(name: string, version: number): Promise<IDBDatabase> {
    return new Promise((resolve, reject) => {
        const request = indexedDB.open(name, version);
        request.onupgradeneeded = () => {
            const db = request.result;
            if (!db.objectStoreNames.contains("pending-uploads")) {
                db.createObjectStore("pending-uploads", { keyPath: "id", autoIncrement: true });
            }
        };
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
}

function getAllFromStore(store: IDBObjectStore): Promise<any[]> {
    return new Promise((resolve, reject) => {
        const req = store.getAll();
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => reject(req.error);
    });
}

// Listen for messages from the main thread
self.addEventListener("message", (event: any) => {
    if (event.data?.type === "CACHE_MODEL") {
        // Pre-cache a model URL sent from the main thread
        const { url } = event.data;
        caches.open(MODEL_CACHE).then((cache) => {
            cache.add(url).catch((err: any) => {
                console.error("[SW] Failed to cache model:", err);
            });
        });
    }
});
