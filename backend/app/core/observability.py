import logging
import json
import uuid
from contextvars import ContextVar
from typing import Optional, Dict, Any
from pythonjsonlogger import jsonlogger
import sys
from datetime import datetime, timezone
from prometheus_client import Counter, Histogram

# Prometheus Metrics
INFERENCE_LATENCY = Histogram(
    'voiceforge_inference_latency_seconds',
    'Model inference latency in seconds',
    ['model']
)
SECURITY_EVENTS = Counter(
    'voiceforge_security_events_total',
    'Total security events',
    ['type', 'severity']
)
SYSTEM_ERRORS = Counter(
    'voiceforge_system_errors_total',
    'Total system errors',
    ['module']
)

# Context variables for correlation
correlation_id_var: ContextVar[Optional[str]] = ContextVar('correlation_id', default=None)
trace_id_var: ContextVar[Optional[str]] = ContextVar('trace_id', default=None)
user_id_var: ContextVar[Optional[str]] = ContextVar('user_id', default=None)

class VoiceForgeFormatter(jsonlogger.JsonFormatter):
    """Structured logging for VoiceForge"""

    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)

        # Add correlation IDs
        log_record['correlation_id'] = correlation_id_var.get()
        log_record['trace_id'] = trace_id_var.get()
        log_record['user_id'] = user_id_var.get()

        # Add source location
        log_record['source'] = {
            'file': record.pathname,
            'line': record.lineno,
            'function': record.funcName,
            'module': record.module
        }

        # Add severity
        log_record['severity'] = record.levelname

        # Add timestamp in ISO format
        log_record['timestamp'] = datetime.now(timezone.utc).isoformat()

        # Service info
        log_record['service'] = 'voiceforge'
        log_record['version'] = '4.0.0'

class ContextInjectionFilter(logging.Filter):
    """Inject context vars into log records"""
    def filter(self, record):
        record.correlation_id = correlation_id_var.get()
        record.trace_id = trace_id_var.get()
        record.user_id = user_id_var.get()
        return True

class ObservabilityManager:
    """Centralized observability for VoiceForge"""

    def __init__(self):
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """Configure structured logging"""
        logger = logging.getLogger('voiceforge_structured')
        logger.setLevel(logging.INFO)

        # Console handler with JSON formatting
        handler = logging.StreamHandler(sys.stdout)
        formatter = VoiceForgeFormatter('%(timestamp)s %(severity)s %(message)s')
        handler.setFormatter(formatter)

        # Add context filter
        handler.addFilter(ContextInjectionFilter())

        logger.addHandler(handler)
        logger.propagate = False

        return logger

    def start_trace(self, operation: str, user_id: Optional[str] = None) -> str:
        """Start a new distributed trace"""
        trace_id = str(uuid.uuid4())
        correlation_id = str(uuid.uuid4())[:8]

        trace_id_var.set(trace_id)
        correlation_id_var.set(correlation_id)
        if user_id:
            import hashlib
            user_id_var.set(hashlib.sha256(user_id.encode()).hexdigest()[:16])

        self.logger.info({
            'event': 'trace_start',
            'operation': operation,
            'trace_id': trace_id,
            'correlation_id': correlation_id
        })

        return trace_id

    def log_inference(
        self,
        model_name: str,
        latency_ms: float,
        confidence: float = 1.0,
        metadata: Dict = None
    ):
        """Log model inference for monitoring"""
        # Record Prometheus Metric
        INFERENCE_LATENCY.labels(model=model_name).observe(latency_ms / 1000.0)

        self.logger.info({
            'event': 'model_inference',
            'model': model_name,
            'latency_ms': round(latency_ms, 2),
            'confidence': round(confidence, 4),
            'metadata': metadata or {}
        })

    def log_security_event(
        self,
        event_type: str,
        severity: str,
        details: Dict,
        action_taken: str = "logged"
    ):
        """Log security events"""
        # Record Prometheus Metric
        SECURITY_EVENTS.labels(type=event_type, severity=severity).inc()

        log_fn = self.logger.warning if severity == "WARNING" else self.logger.error
        log_fn({
            'event': 'security',
            'type': event_type,
            'severity': severity,
            'details': details,
            'action': action_taken,
            'correlation_id': correlation_id_var.get()
        })

    def log_error(self, module: str, error: str):
        """Log system errors"""
        SYSTEM_ERRORS.labels(module=module).inc()
        self.logger.error({
            'event': 'system_error',
            'module': module,
            'error': error,
            'correlation_id': correlation_id_var.get()
        })

# Singleton
_obs_manager = None

def get_observability() -> ObservabilityManager:
    global _obs_manager
    if _obs_manager is None:
        _obs_manager = ObservabilityManager()
    return _obs_manager
