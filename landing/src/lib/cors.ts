/**
 * CORS headers for API routes.
 * Allow same-origin and configured ALLOWED_ORIGIN (e.g. production domain).
 */

export const corsHeaders: Record<string, string> = {
  "Access-Control-Allow-Origin":
    process.env.ALLOWED_ORIGIN ?? "https://voiceforge.vercel.app",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
  "Access-Control-Max-Age": "86400",
};

export function mergeCors(
  existing: Record<string, string> = {}
): Record<string, string> {
  return { ...corsHeaders, ...existing };
}
