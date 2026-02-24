"""
VoiceForge Optimizer Package
Auto-optimization system for performance tuning.
"""

from .models import PerformanceMetric, OptimizationDecision
from .metrics import MetricsCollector
from .strategies import BayesianOptimizer, BottleneckDetector
from .core import AutoOptimizer, create_auto_optimizer, get_auto_optimizer

# Import from sibling optimizer.py file (not self)
import importlib.util
import sys
from pathlib import Path

# Load optimizer.py from parent directory
optimizer_path = Path(__file__).parent.parent / "optimizer.py"
spec = importlib.util.spec_from_file_location("standalone_optimizer", optimizer_path)
standalone_optimizer = importlib.util.module_from_spec(spec)
sys.modules["standalone_optimizer"] = standalone_optimizer
spec.loader.exec_module(standalone_optimizer)

get_optimizer = standalone_optimizer.get_optimizer
SelfOptimizingSystem = standalone_optimizer.SelfOptimizingSystem

__all__ = [
    "PerformanceMetric",
    "OptimizationDecision",
    "MetricsCollector",
    "BayesianOptimizer",
    "BottleneckDetector",
    "AutoOptimizer",
    "create_auto_optimizer",
    "get_auto_optimizer",
    "get_optimizer",
    "SelfOptimizingSystem",
]
