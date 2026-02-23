import { NextResponse } from 'next/server';
import { Redis } from '@upstash/redis';

// Initialize Redis directly here so we don't depend on module scope resolution issues
const redis = process.env.KV_REST_API_URL
    ? new Redis({ url: process.env.KV_REST_API_URL, token: process.env.KV_REST_API_TOKEN || '' })
    : null;

export async function POST(req: Request) {
    if (!redis) {
        return NextResponse.json({ success: false, error: 'Redis not configured' }, { status: 500 });
    }

    try {
        const { hash, result } = await req.json();

        if (!hash || !result) {
            return NextResponse.json({ error: 'Missing hash or result' }, { status: 400 });
        }

        // Save to Redis, expire in 30 days (2592000 seconds)
        await redis.set(`stt:${hash}`, JSON.stringify(result), { ex: 2592000 });

        return NextResponse.json({ success: true });
    } catch (error) {
        console.error("Failed to save to Redis:", error);
        return NextResponse.json({ success: false, error: 'Internal Server Error' }, { status: 500 });
    }
}
