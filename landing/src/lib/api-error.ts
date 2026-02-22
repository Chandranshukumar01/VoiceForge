import { NextResponse } from "next/server";
import { logger } from "@/lib/logger";

export class APIError extends Error {
  constructor(
    public statusCode: number,
    message: string,
    public code?: string,
    public details?: unknown
  ) {
    super(message);
    this.name = "APIError";
  }
}

export function handleAPIError(error: unknown): NextResponse {
  if (error instanceof APIError) {
    return NextResponse.json(
      {
        error: error.message,
        ...(error.code && { code: error.code }),
        ...(error.details != null && { details: error.details }),
      },
      { status: error.statusCode }
    );
  }

  logger.error("Unexpected API error", error, {});
  return NextResponse.json(
    { error: "Internal server error" },
    { status: 500 }
  );
}
