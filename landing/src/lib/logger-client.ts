/**
 * Client-side logger (safe for browser)
 * In production: silent (no console output)
 * In development: uses console for debugging
 */

type LogLevel = 'error' | 'warn' | 'info' | 'debug';

interface LogContext {
  [key: string]: unknown;
}

class ClientLogger {
  private readonly isProduction = process.env.NODE_ENV === 'production';

  private log(level: LogLevel, message: string, context?: LogContext): void {
    // In production, suppress all client-side logs to avoid console clutter
    if (this.isProduction) {
      return;
    }

    // Development: Use console for debugging
    const method =
      level === 'error'
        ? console.error
        : level === 'warn'
          ? console.warn
          : level === 'info'
            ? console.info
            : console.log;

    const prefix = `[${level.toUpperCase()}]`;
    method(prefix, message, context || '');
  }

  error(message: string, error?: Error | unknown, context?: LogContext): void {
    if (this.isProduction) return;

    const errorContext: LogContext = {
      ...context,
    };

    if (error instanceof Error) {
      errorContext.name = error.name;
      errorContext.message = error.message;
      errorContext.stack = error.stack;
    } else if (error !== undefined) {
      errorContext.error = error;
    }

    this.log('error', message, errorContext);
  }

  warn(message: string, context?: LogContext): void {
    this.log('warn', message, context);
  }

  info(message: string, context?: LogContext): void {
    this.log('info', message, context);
  }

  debug(message: string, context?: LogContext): void {
    this.log('debug', message, context);
  }
}

export const logger = new ClientLogger();
