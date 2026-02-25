"""
Sign classification model.
"""

import torch
import torch.nn as nn
from typing import List, Dict


class SignClassifier:
    """Classify hand signs"""

    def __init__(self, num_classes: int = 100):
        self.num_classes = num_classes
        self.model = self._build_model()

    def _build_model(self) -> nn.Module:
        """Build simple CNN classifier"""
        return nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Flatten(),
            nn.Linear(64 * 56 * 56, 256),
            nn.ReLU(),
            nn.Linear(256, self.num_classes)
        )

    def classify(self, hand_roi: torch.Tensor) -> Dict[str, float]:
        """Classify hand ROI"""
        with torch.no_grad():
            logits = self.model(hand_roi.unsqueeze(0))
            probs = torch.softmax(logits, dim=-1)

        top5 = torch.topk(probs[0], 5)
        return {
            'labels': top5.indices.tolist(),
            'scores': top5.values.tolist()
        }
