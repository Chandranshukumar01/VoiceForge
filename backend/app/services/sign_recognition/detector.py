"""
Sign detection utilities.
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional


class SignDetector:
    """Detect hand signs in video frames"""

    def __init__(self):
        self.min_detection_confidence = 0.5
        self.model = None

    def detect_hands(self, frame: np.ndarray) -> List[dict]:
        """Detect hand landmarks in frame"""
        # Placeholder for hand detection
        return []

    def extract_roi(self, frame: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """Extract region of interest"""
        x, y, w, h = bbox
        return frame[y:y+h, x:x+w]
