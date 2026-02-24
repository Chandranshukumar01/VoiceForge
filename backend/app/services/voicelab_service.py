"""
A/B Voice Testing Service (VoiceLab)
Blind comparison of voice clone settings, quality scoring,
and automatic learning of optimal parameters.
"""

import logging
import json
import uuid
import time
import random
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)


@dataclass
class VoiceVariant:
    variant_id: str
    engine: str           # "fish_speech" or "xtts_v2"
    parameters: Dict[str, Any]
    audio_path: Optional[str] = None


@dataclass
class ABTest:
    test_id: str
    text: str
    reference_audio: str
    variant_a: VoiceVariant
    variant_b: VoiceVariant
    created_at: float
    winner: Optional[str] = None     # "a", "b", or "tie"
    score_a: Optional[float] = None  # 1-5 quality score
    score_b: Optional[float] = None
    notes: str = ""
    completed: bool = False


@dataclass
class ParameterInsight:
    parameter: str
    best_value: Any
    win_rate: float
    sample_count: int


class VoiceLabService:
    """
    A/B testing service for voice cloning quality optimization.
    
    Flow:
    1. User provides reference audio + text
    2. System generates 2 variants with different settings
    3. User listens blind (randomized order) and picks winner
    4. System learns which parameters produce better results
    """

    def __init__(self, storage_dir: str = None):
        self.storage_dir = Path(storage_dir or Path.home() / ".voiceforge" / "voicelab")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.tests: Dict[str, ABTest] = {}
        self._load_history()

    def _history_path(self) -> Path:
        return self.storage_dir / "ab_history.json"

    def _load_history(self):
        path = self._history_path()
        if path.exists():
            try:
                with open(path) as f:
                    data = json.load(f)
                for td in data:
                    td["variant_a"] = VoiceVariant(**td["variant_a"])
                    td["variant_b"] = VoiceVariant(**td["variant_b"])
                    test = ABTest(**td)
                    self.tests[test.test_id] = test
            except Exception as e:
                logger.error(f"Failed to load AB history: {e}")

    def _save_history(self):
        data = []
        for t in self.tests.values():
            d = asdict(t)
            data.append(d)
        with open(self._history_path(), "w") as f:
            json.dump(data, f, indent=2)

    def create_test(self, text: str, reference_audio: str,
                    params_a: Dict[str, Any] = None,
                    params_b: Dict[str, Any] = None) -> ABTest:
        """Create a new A/B test with two voice variants"""
        test_id = str(uuid.uuid4())[:8]

        # Default parameter variations to test
        if params_a is None:
            params_a = {
                "engine": "fish_speech",
                "temperature": 0.7,
                "top_p": 0.9,
                "repetition_penalty": 1.0,
            }
        if params_b is None:
            params_b = {
                "engine": "fish_speech",
                "temperature": 0.5,
                "top_p": 0.95,
                "repetition_penalty": 1.2,
            }

        variant_a = VoiceVariant(
            variant_id=f"{test_id}_a",
            engine=params_a.pop("engine", "fish_speech"),
            parameters=params_a,
        )
        variant_b = VoiceVariant(
            variant_id=f"{test_id}_b",
            engine=params_b.pop("engine", "fish_speech"),
            parameters=params_b,
        )

        # Randomize presentation order (blind test)
        if random.random() > 0.5:
            variant_a, variant_b = variant_b, variant_a

        test = ABTest(
            test_id=test_id,
            text=text,
            reference_audio=reference_audio,
            variant_a=variant_a,
            variant_b=variant_b,
            created_at=time.time(),
        )

        self.tests[test_id] = test
        self._save_history()
        logger.info(f"[VoiceLab] Created A/B test {test_id}")
        return test

    def submit_result(self, test_id: str, winner: str,
                      score_a: float = None, score_b: float = None,
                      notes: str = "") -> ABTest:
        """Submit the user's choice for an A/B test"""
        test = self.tests.get(test_id)
        if not test:
            raise ValueError(f"Test {test_id} not found")
        if winner not in ("a", "b", "tie"):
            raise ValueError("Winner must be 'a', 'b', or 'tie'")

        test.winner = winner
        test.score_a = score_a
        test.score_b = score_b
        test.notes = notes
        test.completed = True

        self._save_history()
        logger.info(f"[VoiceLab] Test {test_id} completed: winner={winner}")
        return test

    def get_insights(self) -> List[ParameterInsight]:
        """Analyze completed tests to find best parameters"""
        completed = [t for t in self.tests.values() if t.completed and t.winner != "tie"]
        if not completed:
            return []

        # Track win rates per parameter value
        param_wins: Dict[str, Dict[str, Tuple[int, int]]] = {}

        for test in completed:
            winner_variant = test.variant_a if test.winner == "a" else test.variant_b
            loser_variant = test.variant_b if test.winner == "a" else test.variant_a

            # Engine wins
            key = "engine"
            if key not in param_wins:
                param_wins[key] = {}
            for variant, is_win in [(winner_variant, True), (loser_variant, False)]:
                val = str(variant.engine)
                if val not in param_wins[key]:
                    param_wins[key][val] = (0, 0)
                wins, total = param_wins[key][val]
                param_wins[key][val] = (wins + (1 if is_win else 0), total + 1)

            # Parameter wins
            for param_name in set(list(winner_variant.parameters.keys()) +
                                  list(loser_variant.parameters.keys())):
                if param_name not in param_wins:
                    param_wins[param_name] = {}
                for variant, is_win in [(winner_variant, True), (loser_variant, False)]:
                    val = str(variant.parameters.get(param_name, "N/A"))
                    if val not in param_wins[param_name]:
                        param_wins[param_name][val] = (0, 0)
                    wins, total = param_wins[param_name][val]
                    param_wins[param_name][val] = (wins + (1 if is_win else 0), total + 1)

        insights = []
        for param, values in param_wins.items():
            best_val = None
            best_rate = 0.0
            best_count = 0
            for val, (wins, total) in values.items():
                rate = wins / total if total > 0 else 0
                if rate > best_rate or (rate == best_rate and total > best_count):
                    best_val = val
                    best_rate = rate
                    best_count = total
            if best_val:
                insights.append(ParameterInsight(
                    parameter=param,
                    best_value=best_val,
                    win_rate=round(best_rate * 100, 1),
                    sample_count=best_count,
                ))

        return sorted(insights, key=lambda x: x.win_rate, reverse=True)

    def get_test(self, test_id: str) -> Optional[ABTest]:
        return self.tests.get(test_id)

    def get_pending_tests(self) -> List[ABTest]:
        return [t for t in self.tests.values() if not t.completed]


_voicelab = None

def get_voicelab_service() -> VoiceLabService:
    global _voicelab
    if _voicelab is None:
        _voicelab = VoiceLabService()
    return _voicelab
