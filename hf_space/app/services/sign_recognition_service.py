"""
Sign Language Recognition Service
Uses MediaPipe Holistic for hand/pose tracking and a simple classifier for ASL alphabet.
"""

import os
import logging
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict

logger = logging.getLogger(__name__)

"""
Sign Recognition Service - Compatibility Shim
This module has been refactored into the sign_recognition package.
Import from sign_recognition package for new code.
"""

# Backward compatibility - re-export from new package
try:
    from .sign_recognition import (
        SignDetector as NewSignDetector,
        SignClassifier as NewSignClassifier,
        SignRecognitionService as NewSignRecognitionService,
        get_sign_recognition_service as get_new_sign_service,
    )
except ImportError:
    # Fallback if package is not found
    NewSignDetector = None
    NewSignClassifier = None
    NewSignRecognitionService = None
    get_new_sign_service = None

# Lazy imports for heavy dependencies
_mediapipe = None
_cv2 = None

def _load_mediapipe():
    global _mediapipe
    if _mediapipe is None:
        import mediapipe as mp
        _mediapipe = mp
    return _mediapipe

def _load_cv2():
    global _cv2
    if _cv2 is None:
        import cv2
        _cv2 = cv2
    return _cv2


@dataclass
class HandLandmarks:
    """Normalized hand landmark coordinates"""
    landmarks: List[Tuple[float, float, float]]  # (x, y, z) for each of 21 points
    handedness: str  # "Left" or "Right"
    confidence: float


@dataclass
class SignPrediction:
    """Result of sign language recognition"""
    letter: str
    confidence: float
    landmarks: Optional[Dict] = None


class SignRecognitionService:
    """
    Sign Language Recognition using MediaPipe Holistic.
    
    Current Implementation: ASL Alphabet (A-Z) recognition using hand landmarks.
    Future: Full word/phrase recognition using temporal models.
    """
    
    # ASL Alphabet mapping (simplified - static signs only)
    ASL_LETTERS = list("ABCDEFGHIKLMNOPQRSTUVWXY")  # J and Z require motion
    

    def __init__(self):
        self._holistic = None
        self._hands = None
        self._loaded = False
        
        # LSTM Integration
        self._lstm_model = None
        self._sequence_buffer = []  # Buffer for LSTM temporal context
        self._sequence_length = 30  # Number of frames for LSTM
        self._use_lstm = False
        
    def _ensure_loaded(self):
        """Lazy load MediaPipe models and LSTM"""
        if self._loaded:
            return
            
        mp = _load_mediapipe()
        
        # Use Hands model for better finger tracking
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        self._loaded = True
        logger.info("✅ MediaPipe models loaded for Sign Recognition")
        
        # Try Loading LSTM
        self._load_lstm()
        
    def _load_lstm(self):
        """Attempt to load the trained LSTM model"""
        try:
            import torch
            from app.models.sign_lstm import SignLSTM
            
            # Model path: try relative to current file, then relative to root
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # backend/app/services -> backend/app/models/weights
            weights_dir = os.path.join(os.path.dirname(current_dir), "models", "weights")
            model_path = os.path.join(weights_dir, "sign_lstm_model.pth")
            
            # Fallback for different CWD
            if not os.path.exists(model_path):
                model_path = os.path.join("backend", "app", "models", "weights", "sign_lstm_model.pth")

            if os.path.exists(model_path):
                device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
                self._lstm_model = SignLSTM(num_classes=26).to(device)
                self._lstm_model.load_state_dict(torch.load(model_path, map_location=device))
                self._lstm_model.eval()
                self._use_lstm = True
                logger.info("🧠 SOTA LSTM Sign Model Loaded!")
            else:
                logger.warning("⚠️ LSTM weights not found. Using Rule-Based Fallback.")
                
        except Exception as e:
            logger.error(f"Failed to load LSTM model: {e}")

    def classify_sequence(self, landmarks_seq: List[List[float]]) -> Optional[SignPrediction]:
        """Classify a sequence of landmarks using LSTM"""
        if not self._use_lstm or len(landmarks_seq) != self._sequence_length:
            return None
            
        import torch
        
        try:
            # Prepare input (batch=1, seq=30, features=63)
            device = next(self._lstm_model.parameters()).device
            input_tensor = torch.FloatTensor([landmarks_seq]).to(device)
            
            class_idx, conf = self._lstm_model.predict(input_tensor)
            
            # Map index to letter (Assuming A-Z mapping for now)
            # In a real app, load class_names.json
            letter = self.ASL_LETTERS[class_idx] if class_idx < 26 else "?"
            
            return SignPrediction(
                letter=letter,
                confidence=conf,
                landmarks={} # No single frame landmarks
            )
        except Exception as e:
            logger.error(f"LSTM Prediction error: {e}")
            return None

    def process_frame(self, frame: np.ndarray) -> List[SignPrediction]:
        """
        Process a single video frame and return predictions.
        Supports Hybrid Mode: Rule-based (Fast) + LSTM (Accurate)
        """
        hands = self.extract_hand_landmarks(frame)
        
        predictions = []
        for hand in hands:
            # Base prediction (always available)
            pred = self.classify_letter(hand) # Rule-based
            
            # LSTM Sequence Builder
            if self._use_lstm:
                # Flatten landmarks for LSTM (21 * 3 = 63)
                flat_landmarks = []
                for lm in hand.landmarks:
                    flat_landmarks.extend([lm[0], lm[1], lm[2]])
                
                self._sequence_buffer.append(flat_landmarks)
                
                # Keep buffer size fixed
                if len(self._sequence_buffer) > self._sequence_length:
                    self._sequence_buffer.pop(0) # Sliding window
                
                # If valid sequence, try LSTM
                if len(self._sequence_buffer) == self._sequence_length:
                    lstm_pred = self.classify_sequence(self._sequence_buffer)
                    if lstm_pred and lstm_pred.confidence > pred.confidence:
                        # LSTM overrides rule-based if confident
                        pred.letter = lstm_pred.letter
                        pred.confidence = lstm_pred.confidence
                        # Add metadata
                        pred.landmarks["method"] = "LSTM (SOTA)"
            
            predictions.append(pred)
        
        return predictions

    def extract_hand_landmarks(self, image: np.ndarray) -> List[HandLandmarks]:
        """
        Extract hand landmarks from an image frame.
        
        Args:
            image: BGR image from webcam (numpy array)
            
        Returns:
            List of HandLandmarks for detected hands
        """
        self._ensure_loaded()
        mp = _load_mediapipe()
        cv2 = _load_cv2()
        
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Process with MediaPipe Hands
        results = self._hands.process(rgb_image)
        
        hands = []
        if results.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
                # Extract 21 landmark points
                landmarks = [
                    (lm.x, lm.y, lm.z) 
                    for lm in hand_landmarks.landmark
                ]
                
                # Get handedness
                handedness = "Right"
                if results.multi_handedness:
                    handedness = results.multi_handedness[i].classification[0].label
                    confidence = results.multi_handedness[i].classification[0].score
                else:
                    confidence = 0.5
                
                hands.append(HandLandmarks(
                    landmarks=landmarks,
                    handedness=handedness,
                    confidence=confidence
                ))
        
        return hands
    
    def _normalize_landmarks(self, landmarks: List[Tuple[float, float, float]]) -> np.ndarray:
        """
        Normalize landmarks relative to wrist position and hand size.
        This makes recognition invariant to position and scale.
        """
        arr = np.array(landmarks)
        
        # Translate so wrist (index 0) is at origin
        wrist = arr[0]
        arr = arr - wrist
        
        # Scale by distance from wrist to middle finger MCP (index 9)
        scale = np.linalg.norm(arr[9])
        if scale > 0:
            arr = arr / scale
        
        return arr.flatten()
    
    def classify_letter(self, hand: HandLandmarks) -> SignPrediction:
        """
        Classify a static hand pose as an ASL letter.
        
        This is a simplified rule-based classifier for demo purposes.
        Production would use a trained neural network.
        """
        landmarks = hand.landmarks
        
        # Get finger tip and base positions
        # Landmark indices: thumb=4, index=8, middle=12, ring=16, pinky=20
        thumb_tip = np.array(landmarks[4])
        index_tip = np.array(landmarks[8])
        middle_tip = np.array(landmarks[12])
        ring_tip = np.array(landmarks[16])
        pinky_tip = np.array(landmarks[20])
        
        wrist = np.array(landmarks[0])
        index_mcp = np.array(landmarks[5])
        middle_mcp = np.array(landmarks[9])
        
        # Calculate finger extensions (tip y < mcp y means extended upward)
        index_extended = landmarks[8][1] < landmarks[5][1]
        middle_extended = landmarks[12][1] < landmarks[9][1]
        ring_extended = landmarks[16][1] < landmarks[13][1]
        pinky_extended = landmarks[20][1] < landmarks[17][1]
        
        # Thumb extension (different axis)
        thumb_extended = abs(landmarks[4][0] - landmarks[2][0]) > 0.05
        
        # Simple rule-based classification (expand as needed)
        fingers_up = sum([index_extended, middle_extended, ring_extended, pinky_extended])
        
        letter = "?"
        confidence = 0.5
        
        # A: Fist with thumb to side
        if fingers_up == 0 and thumb_extended:
            letter = "A"
            confidence = 0.8
        
        # B: All fingers up, thumb tucked
        elif fingers_up == 4 and not thumb_extended:
            letter = "B"
            confidence = 0.8
        
        # C: Curved hand (all fingers slightly curled)
        elif fingers_up == 0 and not thumb_extended:
            letter = "C"
            confidence = 0.6
        
        # D: Index up, others down
        elif index_extended and not middle_extended and not ring_extended and not pinky_extended:
            letter = "D"
            confidence = 0.75
        
        # L: Index and thumb extended (L shape)
        elif index_extended and thumb_extended and not middle_extended:
            letter = "L"
            confidence = 0.8
        
        # V: Index and middle extended (peace sign)
        elif index_extended and middle_extended and not ring_extended and not pinky_extended:
            letter = "V"
            confidence = 0.85
        
        # W: Index, middle, ring extended
        elif index_extended and middle_extended and ring_extended and not pinky_extended:
            letter = "W"
            confidence = 0.8
        
        # Y: Thumb and pinky extended
        elif thumb_extended and pinky_extended and not index_extended and not middle_extended:
            letter = "Y"
            confidence = 0.8
        
        # I: Pinky only
        elif pinky_extended and not index_extended and not middle_extended and not ring_extended:
            letter = "I"
            confidence = 0.75
        
        # 5/Open: All five fingers spread
        elif fingers_up == 4 and thumb_extended:
            letter = "5"  # Or could be "HELLO" gesture
            confidence = 0.7
        
        return SignPrediction(
            letter=letter,
            confidence=confidence,
            landmarks={
                "normalized": self._normalize_landmarks(landmarks).tolist()
            }
        )
    
    
    def draw_landmarks(self, frame: np.ndarray, predictions: List[SignPrediction] = None) -> np.ndarray:
        """
        Draw hand landmarks and predictions on frame for visualization.
        """
        self._ensure_loaded()
        mp = _load_mediapipe()
        cv2 = _load_cv2()
        
        annotated = frame.copy()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._hands.process(rgb)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(
                    annotated,
                    hand_landmarks,
                    mp.solutions.hands.HAND_CONNECTIONS,
                    mp.solutions.drawing_styles.get_default_hand_landmarks_style(),
                    mp.solutions.drawing_styles.get_default_hand_connections_style()
                )
        
        # Draw predictions
        if predictions:
            for i, pred in enumerate(predictions):
                text = f"{pred.letter} ({pred.confidence:.0%})"
                cv2.putText(
                    annotated, text, 
                    (10, 30 + i * 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, 
                    (0, 255, 0), 2
                )
        
        return annotated
    
    def cleanup(self):
        """Release resources"""
        if self._hands:
            self._hands.close()
        if self._holistic:
            self._holistic.close()
        self._loaded = False


# Singleton instance
_sign_service: Optional[SignRecognitionService] = None

def get_sign_service() -> SignRecognitionService:
    """Get or create the singleton sign recognition service"""
    global _sign_service
    if _sign_service is None:
        _sign_service = SignRecognitionService()
    return _sign_service

def get_sign_recognition_service() -> SignRecognitionService:
    """Compatibility factory function"""
    return get_sign_service()
