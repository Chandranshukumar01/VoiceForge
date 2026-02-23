import { NextResponse } from 'next/server';
import { put } from '@vercel/blob';

export async function POST(request: Request) {
    try {
        const formData = await request.formData();
        const file = formData.get('audio') as Blob;
        const filename = formData.get('filename') as string;

        if (!file || !filename) {
            return NextResponse.json(
                { error: 'Audio file and filename are required' },
                { status: 400 }
            );
        }

        const { url } = await put(`tts/${filename}.mp3`, file, {
            access: 'public',
            // Tell Vercel Edge to aggressively cache this file
            cacheControlMaxAge: 2592000, // 30 days
        });

        return NextResponse.json({ url });
    } catch (error) {
        console.error('Error uploading to Vercel Blob:', error);
        return NextResponse.json(
            { error: 'Internal server error while saving TTS audio.' },
            { status: 500 }
        );
    }
}
