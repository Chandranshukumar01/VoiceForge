/**
 * Input validation utilities using Zod
 * Type-safe runtime validation for API routes
 */

import { z } from 'zod';

/**
 * Validate authorization header (Bearer token format)
 */
export const authHeaderSchema = z.string().startsWith('Bearer ').min(10);

export function validateAuthHeader(header: string | null): boolean {
  if (!header) return false;
  return authHeaderSchema.safeParse(header).success;
}

/**
 * API request validation schemas
 */
export const apiRequestSchemas = {
  // Example: For future POST endpoints
  // createPost: z.object({
  //   title: z.string().min(1).max(200),
  //   content: z.string().min(1),
  // }),
};

/**
 * Validate and parse request body
 */
export async function validateRequestBody<T>(
  request: Request,
  schema: z.ZodSchema<T>
): Promise<{ success: true; data: T } | { success: false; error: string }> {
  try {
    const body = await request.json();
    const result = schema.safeParse(body);
    
    if (result.success) {
      return { success: true, data: result.data };
    } else {
      return {
        success: false,
        error: result.error.issues.map(e => `${e.path.join('.')}: ${e.message}`).join(', '),
      };
    }
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Invalid JSON',
    };
  }
}
