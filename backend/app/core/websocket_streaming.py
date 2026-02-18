"""
WebSocket Streaming - Compatibility Shim
This module has been refactored into the websocket package.
Import from websocket package for new code.
"""

# Backward compatibility - re-export from new package
from .websocket import (
    ConnectionManager,
    TranscriptionStreamer,
    WebSocketManager,
    get_websocket_manager,
)

__all__ = [
    "ConnectionManager",
    "TranscriptionStreamer",
    "WebSocketManager",
    "get_websocket_manager",
]
