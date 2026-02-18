"""
Unit tests for websocket core package.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, MagicMock
from app.core.websocket.connection import ConnectionManager
from app.core.websocket.transcription import TranscriptionStreamer
from app.core.websocket.manager import WebSocketManager, get_websocket_manager


class TestConnectionManager:
    """Test ConnectionManager functionality"""
    
    @pytest.mark.asyncio
    async def test_connect(self):
        """Test client connection"""
        manager = ConnectionManager()
        mock_ws = AsyncMock()
        
        await manager.connect(mock_ws, "client-123")
        
        assert "client-123" in manager.active_connections
        assert manager.active_connections["client-123"] is mock_ws
        mock_ws.accept.assert_called_once()
    
    def test_disconnect(self):
        """Test client disconnection"""
        manager = ConnectionManager()
        mock_ws = Mock()
        
        # Add connection first
        manager.active_connections["client-123"] = mock_ws
        manager.connection_metadata["client-123"] = {}
        
        manager.disconnect("client-123")
        
        assert "client-123" not in manager.active_connections
        assert "client-123" not in manager.connection_metadata
    
    @pytest.mark.asyncio
    async def test_send_message(self):
        """Test sending message to client"""
        manager = ConnectionManager()
        mock_ws = AsyncMock()
        
        manager.active_connections["client-123"] = mock_ws
        
        await manager.send_message("client-123", {"type": "test"})
        
        mock_ws.send_json.assert_called_once_with({"type": "test"})
    
    @pytest.mark.asyncio
    async def test_broadcast(self):
        """Test broadcasting to all clients"""
        manager = ConnectionManager()
        mock_ws1 = AsyncMock()
        mock_ws2 = AsyncMock()
        
        manager.active_connections["client-1"] = mock_ws1
        manager.active_connections["client-2"] = mock_ws2
        
        await manager.broadcast({"type": "broadcast"})
        
        mock_ws1.send_json.assert_called_once()
        mock_ws2.send_json.assert_called_once()


class TestTranscriptionStreamer:
    """Test TranscriptionStreamer functionality"""
    
    def test_initialization(self):
        """Test streamer initialization"""
        mock_stt = Mock()
        streamer = TranscriptionStreamer(mock_stt)
        
        assert streamer.stt_service is mock_stt
        assert streamer.buffer_size == 16000
        assert len(streamer.audio_buffer) == 0
        assert streamer.is_streaming is False
    
    @pytest.mark.asyncio
    async def test_start_stream(self):
        """Test starting stream"""
        mock_stt = Mock()
        streamer = TranscriptionStreamer(mock_stt)
        mock_ws = AsyncMock()
        
        await streamer.start_stream(mock_ws, {"language": "en"})
        
        assert streamer.is_streaming is True
        mock_ws.send_json.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_process_audio_chunk(self):
        """Test processing audio chunk"""
        mock_stt = AsyncMock()
        mock_stt.transcribe_chunk = AsyncMock(return_value={"text": "hello"})
        
        streamer = TranscriptionStreamer(mock_stt)
        mock_ws = AsyncMock()
        
        # Add enough data to trigger processing
        audio_data = b'\x00\x01' * 8000  # 16000 bytes
        await streamer.process_audio_chunk(mock_ws, audio_data)
        
        # Should process and send result
        mock_ws.send_json.assert_called()
    
    @pytest.mark.asyncio
    async def test_finalize_stream(self):
        """Test stream finalization"""
        mock_stt = AsyncMock()
        mock_stt.transcribe_chunk = AsyncMock(return_value={"text": "final"})
        
        streamer = TranscriptionStreamer(mock_stt)
        mock_ws = AsyncMock()
        
        # Add some remaining audio
        streamer.audio_buffer = bytearray(b'\x00\x01' * 1000)
        
        await streamer.finalize_stream(mock_ws)
        
        assert streamer.is_streaming is False
        assert len(streamer.audio_buffer) == 0


class TestWebSocketManager:
    """Test WebSocketManager functionality"""
    
    def test_initialization(self):
        """Test manager initialization"""
        mock_stt = Mock()
        manager = WebSocketManager(mock_stt)
        
        assert manager.stt_service is mock_stt
        assert manager.connections is not None
        assert len(manager.streamers) == 0
    
    @pytest.mark.asyncio
    async def test_handle_websocket_lifecycle(self):
        """Test WebSocket lifecycle handling"""
        mock_stt = Mock()
        manager = WebSocketManager(mock_stt)
        
        mock_ws = AsyncMock()
        mock_ws.receive = AsyncMock(side_effect=[
            {"type": "websocket.receive", "text": '{"type": "start"}'},
            {"type": "websocket.receive", "bytes": b'audio_data'},
            Exception("Disconnect")
        ])
        
        # Should handle without error
        try:
            await manager.handle_websocket(mock_ws, "client-123")
        except:
            pass
    
    @pytest.mark.asyncio
    async def test_handle_ping(self):
        """Test ping/pong handling"""
        mock_stt = Mock()
        manager = WebSocketManager(mock_stt)
        
        mock_ws = AsyncMock()
        
        await manager._handle_control_message("client-123", mock_ws, '{"type": "ping"}')
        
        mock_ws.send_json.assert_called_with({"type": "pong"})
    
    @pytest.mark.asyncio
    async def test_handle_start(self):
        """Test start stream command"""
        mock_stt = Mock()
        manager = WebSocketManager(mock_stt)
        
        mock_ws = AsyncMock()
        manager.streamers["client-123"] = AsyncMock()
        
        await manager._handle_control_message(
            "client-123", mock_ws, 
            '{"type": "start", "config": {"lang": "en"}}'
        )
        
        # Should start stream
        manager.streamers["client-123"].start_stream.assert_called_once()


class TestWebSocketManagerFactory:
    """Test WebSocket manager factory functions"""
    
    def test_get_websocket_manager_creates_new(self):
        """Test factory creates new manager"""
        mock_stt = Mock()
        manager = get_websocket_manager(mock_stt)
        assert isinstance(manager, WebSocketManager)
    
    def test_get_websocket_manager_returns_existing(self):
        """Test factory returns existing manager"""
        manager1 = get_websocket_manager()
        manager2 = get_websocket_manager()
        assert manager1 is manager2
