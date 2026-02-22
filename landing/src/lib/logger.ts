/**
 * Production-ready logger with structured logging
 * In production: outputs JSON for Vercel logs
 * In development: uses console with colors
 * Ready for Sentry integration
 */

type LogLevel = 'error' | 'warn' | 'info' | 'debug';

interface LogContext {
  [key: string]: unknown;
}

interface ErrorContext {
  name?: string;
  message?: string;
  stack?: string;
  code?: string;
  [key: string]: unknown;
}

class Logger {
  private readonly isProduction = process.env.NODE_ENV === 'production';

  private log(level: LogLevel, message: string, context?: LogContext): void {
    if (this.isProduction) {
      // Production: Structured JSON for Vercel logs and future Sentry integration
      const logEntry = {
        level,
        message,
        timestamp: new Date().toISOString(),
        ...context,
      };
      // Vercel automatically captures console output
      console.log(JSON.stringify(logEntry));
    } else {
      // Development: Use console with colors for readability
      const method =
        level === 'error'
          ? console.error
          : level === 'warn'
            ? console.warn
            : console.log;
      const prefix = `[${level.toUpperCase()}]`;
      method(prefix, message, context || '');
    }
  }

  error(message: string, error?: Error | unknown, context?: LogContext): void {
    const errorContext: ErrorContext = {
      ...context,
    };

    if (error instanceof Error) {
      errorContext.name = error.name;
      errorContext.message = error.message;
      errorContext.stack = error.stack;
      if ('code' in error) {
        errorContext.code = String(error.code);
      }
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
    if (!this.isProduction) {
      this.log('debug', message, context);
    }
  }
}

export const logger = new Logger();
