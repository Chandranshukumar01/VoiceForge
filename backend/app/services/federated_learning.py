"""
CRDT Federated Learning Service
G-Set + LWW-Map for model deltas — enables multiple VoiceForge instances
to collaboratively improve models without centralizing data.
Privacy-preserving: only deltas (gradients) are shared, never raw data.
"""

import logging
import json
import time
import hashlib
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional, Set
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class LWWEntry:
    """Last-Writer-Wins Register"""
    value: Any
    timestamp: float
    node_id: str


@dataclass
class ModelDelta:
    """A gradient delta from a local training step"""
    model_id: str
    layer_name: str
    delta_hash: str
    delta_values: List[float]  # Compressed gradient
    timestamp: float
    node_id: str
    epoch: int = 0


class GSet:
    """Grow-only Set CRDT — elements can be added but never removed"""

    def __init__(self):
        self._elements: Set[str] = set()

    def add(self, element: str):
        self._elements.add(element)

    def lookup(self, element: str) -> bool:
        return element in self._elements

    def merge(self, other: "GSet"):
        self._elements = self._elements.union(other._elements)

    def elements(self) -> Set[str]:
        return self._elements.copy()

    def to_dict(self) -> List[str]:
        return sorted(list(self._elements))

    @classmethod
    def from_dict(cls, data: List[str]) -> "GSet":
        gs = cls()
        gs._elements = set(data)
        return gs


class LWWMap:
    """Last-Writer-Wins Map CRDT — concurrent writes resolved by timestamp"""

    def __init__(self):
        self._entries: Dict[str, LWWEntry] = {}

    def set(self, key: str, value: Any, node_id: str):
        ts = time.time()
        existing = self._entries.get(key)
        if existing is None or ts > existing.timestamp:
            self._entries[key] = LWWEntry(value=value, timestamp=ts, node_id=node_id)

    def get(self, key: str) -> Optional[Any]:
        entry = self._entries.get(key)
        return entry.value if entry else None

    def merge(self, other: "LWWMap"):
        for key, other_entry in other._entries.items():
            existing = self._entries.get(key)
            if existing is None or other_entry.timestamp > existing.timestamp:
                self._entries[key] = other_entry

    def to_dict(self) -> Dict[str, Any]:
        return {
            k: {"value": v.value, "timestamp": v.timestamp, "node_id": v.node_id}
            for k, v in self._entries.items()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LWWMap":
        lww = cls()
        for k, v in data.items():
            lww._entries[k] = LWWEntry(
                value=v["value"], timestamp=v["timestamp"], node_id=v["node_id"]
            )
        return lww


class CRDTFederatedLearning:
    """
    Federated learning using CRDTs for conflict-free model improvement.
    
    Architecture:
    - Each node trains locally and produces gradient deltas
    - Deltas are stored in a GSet (immutable, grow-only)
    - Model metadata (version, accuracy, config) in LWW-Map
    - Nodes exchange CRDT state, merge is automatic
    - No central server required — fully P2P compatible
    """

    def __init__(self, node_id: str = None, storage_dir: str = None):
        self.node_id = node_id or hashlib.sha256(
            str(time.time()).encode()
        ).hexdigest()[:12]
        
        self.storage_dir = Path(storage_dir or Path.home() / ".voiceforge" / "federated")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        # CRDTs
        self.delta_set = GSet()          # All known deltas (by hash)
        self.model_meta = LWWMap()       # Model metadata
        self.deltas: Dict[str, ModelDelta] = {}  # Full delta storage

        self._load_state()

    def _load_state(self):
        state_file = self.storage_dir / "crdt_state.json"
        if state_file.exists():
            try:
                with open(state_file) as f:
                    data = json.load(f)
                self.delta_set = GSet.from_dict(data.get("delta_set", []))
                self.model_meta = LWWMap.from_dict(data.get("model_meta", {}))
                for dh, dd in data.get("deltas", {}).items():
                    self.deltas[dh] = ModelDelta(**dd)
            except Exception as e:
                logger.error(f"Failed to load CRDT state: {e}")

    def _save_state(self):
        state_file = self.storage_dir / "crdt_state.json"
        data = {
            "delta_set": self.delta_set.to_dict(),
            "model_meta": self.model_meta.to_dict(),
            "deltas": {k: asdict(v) for k, v in self.deltas.items()},
        }
        with open(state_file, "w") as f:
            json.dump(data, f)

    def submit_delta(self, model_id: str, layer_name: str,
                     delta_values: List[float], epoch: int = 0) -> ModelDelta:
        """Submit a local training delta"""
        delta_hash = hashlib.sha256(
            json.dumps({"model": model_id, "layer": layer_name, 
                        "values": delta_values[:10], "node": self.node_id}).encode()
        ).hexdigest()[:16]

        delta = ModelDelta(
            model_id=model_id,
            layer_name=layer_name,
            delta_hash=delta_hash,
            delta_values=delta_values,
            timestamp=time.time(),
            node_id=self.node_id,
            epoch=epoch,
        )

        self.delta_set.add(delta_hash)
        self.deltas[delta_hash] = delta
        
        # Update model version
        current_version = self.model_meta.get(f"{model_id}:version") or 0
        self.model_meta.set(f"{model_id}:version", current_version + 1, self.node_id)
        self.model_meta.set(f"{model_id}:last_update", time.time(), self.node_id)

        self._save_state()
        logger.info(f"[FL] Delta submitted: {delta_hash} for {model_id}/{layer_name}")
        return delta

    def merge_remote_state(self, remote_state: Dict[str, Any]) -> Dict[str, int]:
        """Merge state received from a remote peer"""
        remote_delta_set = GSet.from_dict(remote_state.get("delta_set", []))
        remote_meta = LWWMap.from_dict(remote_state.get("model_meta", {}))

        # Find new deltas we don't have
        new_hashes = remote_delta_set.elements() - self.delta_set.elements()
        
        # Merge CRDTs (conflict-free by definition)
        self.delta_set.merge(remote_delta_set)
        self.model_meta.merge(remote_meta)

        # Store new deltas
        new_count = 0
        for dh, dd in remote_state.get("deltas", {}).items():
            if dh in new_hashes:
                self.deltas[dh] = ModelDelta(**dd)
                new_count += 1

        self._save_state()
        logger.info(f"[FL] Merged remote state: {new_count} new deltas")
        return {"new_deltas": new_count, "total_deltas": len(self.deltas)}

    def get_state_for_sync(self) -> Dict[str, Any]:
        """Export current CRDT state for sharing with peers"""
        return {
            "delta_set": self.delta_set.to_dict(),
            "model_meta": self.model_meta.to_dict(),
            "deltas": {k: asdict(v) for k, v in self.deltas.items()},
            "node_id": self.node_id,
        }

    def get_aggregated_deltas(self, model_id: str, layer_name: str) -> List[float]:
        """Average all deltas for a specific model layer (FedAvg)"""
        matching = [
            d for d in self.deltas.values()
            if d.model_id == model_id and d.layer_name == layer_name
        ]
        if not matching:
            return []

        # FedAvg: average all deltas
        num = len(matching)
        length = len(matching[0].delta_values)
        averaged = [0.0] * length
        for delta in matching:
            for i, v in enumerate(delta.delta_values):
                if i < length:
                    averaged[i] += v / num
        return averaged


_fl_instance = None

def get_federated_learning() -> CRDTFederatedLearning:
    global _fl_instance
    if _fl_instance is None:
        _fl_instance = CRDTFederatedLearning()
    return _fl_instance
