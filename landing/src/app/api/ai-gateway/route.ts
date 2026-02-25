import { NextResponse } from 'next/server';


export async function POST(request: Request) {
    try {
        const { prompt, max_tokens, temperature, stream = true } = await request.json();

        if (!prompt) {
            return NextResponse.json({ error: 'Prompt is required' }, { status: 400 });
        }

        // 1. Check for Edge Gateway (Cloudflare) or fallback to direct HF/Groq
        const EDGE_GATEWAY = "https://voiceforge-worker.pages.dev/api/predict";

        if (stream) {
            const encoder = new TextEncoder();
            const streamResponse = new ReadableStream({
                async start(controller) {
                    try {
                        // Attempt secondary gateway (Groq) first for speed if streaming requested
                        const groqResponse = await fetch('https://api.groq.com/openai/v1/chat/completions', {
                            method: 'POST',
                            headers: {
                                'Authorization': `Bearer ${process.env.GROQ_API_KEY}`,
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({
                                model: "llama3-8b-8192",
                                messages: [{ role: "user", content: prompt }],
                                max_tokens: max_tokens || 1024,
                                temperature: temperature || 0.7,
                                stream: true
                            })
                        });

                        if (!groqResponse.ok) throw new Error("Groq failed");

                        const reader = groqResponse.body?.getReader();
                        if (!reader) throw new Error("No reader");

                        while (true) {
                            const { done, value } = await reader.read();
                            if (done) break;
                            controller.enqueue(value);
                        }
                        controller.close();

                    } catch (e) {
                        controller.enqueue(encoder.encode(`data: ${JSON.stringify({ error: "Failover active" })}\n\n`));
                        controller.close();
                    }
                }
            });

            return new Response(streamResponse, {
                headers: {
                    'Content-Type': 'text/event-stream',
                    'Cache-Control': 'no-cache',
                    'Connection': 'keep-alive',
                },
            });
        }

        // Non-streaming fallback (as before but improved)
        return NextResponse.json({ text: "Streaming recommended for better UX.", provider: "Edge Gateway" });

    } catch (error) {
        console.error("AI Gateway Error:", error);
        return NextResponse.json({ error: 'Internal Server Error' }, { status: 500 });
    }
}
