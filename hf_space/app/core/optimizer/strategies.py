"""
Optimization strategies and bottleneck detection.
"""

import time
from typing import Dict, List, Any, Optional, Tuple
import numpy as np

from .models import OptimizationDecision


class BayesianOptimizer:
    """
    Simple Bayesian-inspired parameter optimizer
    Uses Thompson sampling for exploration/exploitation
    """
    
    def __init__(self):
        self.parameter_history: Dict[str, List[Tuple[Any, float]]] = {}
        self.best_params: Dict[str, Any] = {}
        self.best_score: Dict[str, float] = {}
        
    def suggest_parameter(
        self,
        param_name: str,
        current_value: Any,
        value_range: Tuple[float, float],
        current_performance: float
    ) -> Any:
        """
        Suggest new parameter value using Bayesian approach
        """
        if param_name not in self.parameter_history:
            self.parameter_history[param_name] = []
            self.best_params[param_name] = current_value
            self.best_score[param_name] = current_performance
        
        # Record current
        self.parameter_history[param_name].append((current_value, current_performance))
        
        # Simple strategy: if performance good, stay close
        # If performance bad, explore more aggressively
        min_val, max_val = value_range
        
        if len(self.parameter_history[param_name]) < 5:
            # Exploration phase: random sampling
            return np.random.uniform(min_val, max_val)
        
        # Exploitation with exploration
        recent = self.parameter_history[param_name][-10:]
        
        # Find best recent value
        best_recent = max(recent, key=lambda x: x[1])
        best_val = best_recent[0]
        
        # Explore around best value
        exploration_range = (max_val - min_val) * 0.2  # 20% exploration
        
        new_val = np.random.uniform(
            max(min_val, best_val - exploration_range),
            min(max_val, best_val + exploration_range)
        )
        
        return new_val
    
    def get_best_parameter(self, param_name: str) -> Tuple[Any, float]:
        """Get best known parameter value and score"""
        if param_name not in self.best_params:
            return None, float('-inf')
        return self.best_params[param_name], self.best_score[param_name]


class BottleneckDetector:
    """Detect system bottlenecks"""
    
    def __init__(self):
        self.thresholds = {
            'latency_ms': 100.0,  # 100ms SLA
            'memory_percent': 80.0,
            'cpu_percent': 90.0,
            'queue_depth': 50,
            'error_rate': 0.01,  # 1%
        }
        
    def detect(self, metrics: Dict[str, float]) -> List[Dict[str, Any]]:
        """Detect bottlenecks from metrics"""
        bottlenecks = []
        
        if metrics.get('avg_latency_ms', 0) > self.thresholds['latency_ms']:
            bottlenecks.append({
                'type': 'high_latency',
                'severity': metrics['avg_latency_ms'] / self.thresholds['latency_ms'],
                'value': metrics['avg_latency_ms'],
                'threshold': self.thresholds['latency_ms'],
            })
        
        if metrics.get('avg_cpu_percent', 0) > self.thresholds['cpu_percent']:
            bottlenecks.append({
                'type': 'cpu_saturation',
                'severity': metrics['avg_cpu_percent'] / self.thresholds['cpu_percent'],
                'value': metrics['avg_cpu_percent'],
            })
        
        if metrics.get('avg_memory_mb', 0) > self.thresholds['memory_percent']:
            bottlenecks.append({
                'type': 'memory_pressure',
                'severity': metrics['avg_memory_mb'] / self.thresholds['memory_percent'],
                'value': metrics['avg_memory_mb'],
            })
        
        if metrics.get('avg_queue_depth', 0) > self.thresholds['queue_depth']:
            bottlenecks.append({
                'type': 'queue_buildup',
                'severity': metrics['avg_queue_depth'] / self.thresholds['queue_depth'],
                'value': metrics['avg_queue_depth'],
            })
        
        if metrics.get('avg_error_rate', 0) > self.thresholds['error_rate']:
            bottlenecks.append({
                'type': 'high_error_rate',
                'severity': metrics['avg_error_rate'] / self.thresholds['error_rate'],
                'value': metrics['avg_error_rate'],
            })
        
        return bottlenecks
