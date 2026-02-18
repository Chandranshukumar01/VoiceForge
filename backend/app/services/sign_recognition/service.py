"""
Sign recognition service implementation.
"""

import logging
from typing import Optional, List, Dict, Any
import numpy as np

from .detector import SignDetector
from .classifier import SignClassifier

logger = logging.getLogger(__name__)


class SignRecognitionService:
    """
    ConvNeXt FER+ for sign language recognition
    """
    
    def __init__(self):
        self.detector = SignDetector()
        self.classifier = SignClassifier(num_classes=100)
        self.confidence_threshold = 0.7
    
    async def recognize(self, video_frames: List[np.ndarray]) -> Dict[str, Any]:
        """Recognize signs from video frames"""
        predictions = []
        
        for frame in video_frames:
            # Detect hands
            hands = self.detector.detect_hands(frame)
            
            for hand in hands:
                # Extract ROI
                roi = self.detector.extract_roi(frame, hand['bbox'])
                
                # Classify
                result = self.classifier.classify(roi)
                
                if max(result['scores']) > self.confidence_threshold:
                    predictions.append({
                        'timestamp': hand.get('timestamp'),
                        'sign': result['labels'][0],
                        'confidence': result['scores'][0]
                    })
        
        return {
            'predictions': predictions,
            'count': len(predictions)
        }
    
    def get_supported_signs(self) -> List[str]:
        """Get list of supported sign classes"""
        return [f"sign_{i}" for i in range(100)]


# Singleton
_service: Optional[SignRecognitionService] = None


def get_sign_recognition_service() -> SignRecognitionService:
    """Get singleton service instance"""
    global _service
    if _service is None:
        _service = SignRecognitionService()
    return _service
