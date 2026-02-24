"""
WebRTC P2P Model Sync Service
Enables peer-to-peer model sharing between VoiceForge instances
without any central server. Uses WebRTC DataChannel for transfer.
Backend counterpart manages signaling and peer registry.
"""

import logging
import json
import asyncio
import time
from dataclasses import dataclass, asdict
from typing import Dict, Any, List, Optional, Set
from fastapi import WebSocket

logger = logging.getLogger(__name__)


@dataclass
class PeerInfo:
    peer_id: str
    address: str
    capabilities: List[str]   # e.g. ["stt", "tts", "clone"]
    models_available: List[str]
    last_seen: float
    is_online: bool = True


class WebRTCSignalingServer:
    """
    Lightweight signaling server for WebRTC peer discovery.
    Peers exchange SDP offers/answers and ICE candidates through
    this server, then communicate directly via DataChannel.
    """

    def __init__(self):
        self.peers: Dict[str, PeerInfo] = {}
        self.connections: Dict[str, WebSocket] = {}
        self.pending_offers: Dict[str, Dict[str, Any]] = {}

    async def register_peer(self, ws: WebSocket, peer_id: str, 
                            capabilities: List[str], models: List[str]):
        self.connections[peer_id] = ws
        self.peers[peer_id] = PeerInfo(
            peer_id=peer_id,
            address=f"{ws.client.host}:{ws.client.port}" if ws.client else "unknown",
            capabilities=capabilities,
            models_available=models,
            last_seen=time.time(),
        )
        logger.info(f"[P2P] Peer registered: {peer_id} with {len(models)} models")

        # Notify other peers
        await self._broadcast({
            "type": "peer_joined",
            "peer": asdict(self.peers[peer_id]),
        }, exclude=peer_id)

    async def unregister_peer(self, peer_id: str):
        self.connections.pop(peer_id, None)
        if peer_id in self.peers:
            self.peers[peer_id].is_online = False
        
        await self._broadcast({
            "type": "peer_left",
            "peer_id": peer_id,
        }, exclude=peer_id)
        logger.info(f"[P2P] Peer left: {peer_id}")

    async def handle_signal(self, from_peer: str, message: Dict[str, Any]):
        """Route signaling messages between peers"""
        target = message.get("target")
        msg_type = message.get("type")

        if not target or target not in self.connections:
            return

        if msg_type == "offer":
            await self._send(target, {
                "type": "offer",
                "from": from_peer,
                "sdp": message.get("sdp"),
            })
        elif msg_type == "answer":
            await self._send(target, {
                "type": "answer",
                "from": from_peer,
                "sdp": message.get("sdp"),
            })
        elif msg_type == "ice-candidate":
            await self._send(target, {
                "type": "ice-candidate",
                "from": from_peer,
                "candidate": message.get("candidate"),
            })
        elif msg_type == "model-request":
            await self._send(target, {
                "type": "model-request",
                "from": from_peer,
                "model_id": message.get("model_id"),
            })

    def get_online_peers(self) -> List[PeerInfo]:
        now = time.time()
        online = []
        for p in self.peers.values():
            if p.is_online and (now - p.last_seen) < 300:
                online.append(p)
        return online

    def find_peers_with_model(self, model_id: str) -> List[PeerInfo]:
        return [
            p for p in self.get_online_peers()
            if model_id in p.models_available
        ]

    async def _send(self, peer_id: str, message: Dict[str, Any]):
        ws = self.connections.get(peer_id)
        if ws:
            try:
                await ws.send_json(message)
            except Exception as e:
                logger.error(f"[P2P] Send failed to {peer_id}: {e}")
                await self.unregister_peer(peer_id)

    async def _broadcast(self, message: Dict[str, Any], exclude: str = None):
        for pid, ws in list(self.connections.items()):
            if pid != exclude:
                try:
                    await ws.send_json(message)
                except Exception:
                    await self.unregister_peer(pid)


_signaling_server = None

def get_signaling_server() -> WebRTCSignalingServer:
    global _signaling_server
    if _signaling_server is None:
        _signaling_server = WebRTCSignalingServer()
    return _signaling_server
