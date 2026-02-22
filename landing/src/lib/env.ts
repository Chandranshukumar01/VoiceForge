/**
 * Optional environment validation (Zod).
 * Use for type-safe env access; parse is lazy so build works without env set.
 */

import { z } from "zod";

const envSchema = z.object({
  NODE_ENV: z.enum(["development", "production", "test"]).default("development"),
  KV_REST_API_URL: z.string().optional(),
  KV_REST_API_TOKEN: z.string().optional(),
  GITHUB_TOKEN: z.string().optional(),
  CRON_SECRET: z.string().optional(),
  ALLOWED_ORIGIN: z.string().optional(),
});

export type Env = z.infer<typeof envSchema>;

let _env: Env | null = null;

export function getEnv(): Env {
  if (_env) return _env;
  const result = envSchema.safeParse(process.env);
  if (result.success) {
    _env = result.data;
    return _env;
  }
  _env = {
    NODE_ENV: (process.env.NODE_ENV as Env["NODE_ENV"]) ?? "development",
    KV_REST_API_URL: process.env.KV_REST_API_URL,
    KV_REST_API_TOKEN: process.env.KV_REST_API_TOKEN,
    GITHUB_TOKEN: process.env.GITHUB_TOKEN,
    CRON_SECRET: process.env.CRON_SECRET,
    ALLOWED_ORIGIN: process.env.ALLOWED_ORIGIN,
  };
  return _env;
}
