import { NextResponse } from 'next/server';

// We implement an AI gateway pattern: Primary OpenRouter, Secondary Groq for maximum uptime/speed
export async function POST(request: Request) {
    try {
        const { prompt, max_tokens, temperature } = await request.json();

        if (!prompt) {
            return NextResponse.json({ error: 'Prompt is required' }, { status: 400 });
        }

        // Attempt 1: OpenRouter (Llama 3 8B Instruction - Extremely fast and free tier available)
        try {
            if (process.env.OPENROUTER_API_KEY) {
                const orResponse = await fetch('https://openrouter.ai/api/v1/chat/completions', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${process.env.OPENROUTER_API_KEY}`,
                        'Content-Type': 'application/json',
                        'HTTP-Referer': 'https://voiceforge.vercel.app',
                    },
                    body: JSON.stringify({
                        model: "meta-llama/llama-3-8b-instruct:free",
                        messages: [{ role: "user", content: prompt }],
                        max_tokens: max_tokens || 1024,
                        temperature: temperature || 0.7,
                    })
                });

                if (orResponse.ok) {
                    const data = await orResponse.json();
                    return NextResponse.json({
                        text: data.choices[0].message.content,
                        provider: 'OpenRouter Edge',
                        latency: 'fast',
                    });
                }
            }
        } catch (e) {
            console.warn("OpenRouter attempt failed, failing over to Groq...", e);
        }

        // Attempt 2: Groq (Llama 3 8B via ultra-fast LPU)
        try {
            if (process.env.GROQ_API_KEY) {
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
                    })
                });

                if (groqResponse.ok) {
                    const data = await groqResponse.json();
                    return NextResponse.json({
                        text: data.choices[0].message.content,
                        provider: 'Groq Edge LPU',
                        latency: 'ultra-fast',
                    });
                }
            }
        } catch (e) {
            console.warn("Groq attempt failed", e);
        }

        return NextResponse.json(
            { error: 'All AI Gateway failovers exhausted. Check API keys.' },
            { status: 503 }
        );

    } catch (error) {
        console.error("AI Gateway Error:", error);
        return NextResponse.json({ error: 'Internal Server Error' }, { status: 500 });
    }
}
