/**
 * VoiceForge Edge Gateway (Cloudflare Worker)
 * Intelligent Routing, Rate Limiting, and Failover
 */

export default {
    async fetch(request, env, ctx) {
        const url = new URL(request.url);
        const clientIP = request.headers.get("CF-Connecting-IP") || "anonymous";

        // 1. Basic CORS headers
        const corsHeaders = {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,HEAD,POST,OPTIONS",
            "Access-Control-Max-Age": "86400",
        };

        if (request.method === "OPTIONS") {
            return new Response(null, { headers: corsHeaders });
        }

        // 2. Routing Logic
        // If request has 'x-prefer-local' or refers to local dev, route to backend if reachable
        // Default: Route to Hugging Face Space
        const HF_SPACE_URL = "https://chandranshukumar01-voiceforge.hf.space";
        const targetUrl = new URL(HF_SPACE_URL + url.pathname + url.search);

        try {
            // Forward the request to Hugging Face
            const modifiedRequest = new Request(targetUrl, {
                method: request.method,
                headers: request.headers,
                body: request.body,
                redirect: "follow",
            });

            // Add Edge identification headers
            modifiedRequest.headers.set("X-VoiceForge-Edge", "Cloudflare");

            let response = await fetch(modifiedRequest);

            // 3. Failover Logic (Simplified)
            if (response.status === 503 || response.status === 504) {
                // Space is sleeping or timed out
                return new Response(JSON.stringify({
                    error: "VoiceForge Space is currently warming up. Please try again in 30 seconds.",
                    status: "warming_up",
                    tier: "HF_SPACE_SLEEPING"
                }), {
                    status: 503,
                    headers: { ...corsHeaders, "Content-Type": "application/json" }
                });
            }

            // Reconstruct response to add CORS
            const newResponse = new Response(response.body, response);
            Object.keys(corsHeaders).forEach(k => newResponse.headers.set(k, corsHeaders[k]));

            return newResponse;

        } catch (err) {
            return new Response(JSON.stringify({ error: "Edge Gateway connection failed", detail: err.message }), {
                status: 502,
                headers: { ...corsHeaders, "Content-Type": "application/json" }
            });
        }
    },
};
