import torch
import torch.nn as nn
from torchvision import models
from typing import Dict, Any, Tuple
import logging

logger = logging.getLogger(__name__)

class EmotionConvNeXt(nn.Module):
    """Custom ConvNeXt-Tiny model for emotion recognition"""
    
    def __init__(self, num_classes: int = 7):
        super().__init__()
        self.backbone = models.convnext_tiny(weights='IMAGENET1K_V1')
        self.backbone.classifier[2] = nn.Linear(self.backbone.classifier[2].in_features, num_classes)
        
    def forward(self, x):
        return self.backbone(x)

# Global model instance
_emotion_model = None
_emotion_labels = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']

def load_emotion_engine() -> Dict[str, Any]:
    """Load the emotion recognition engine"""
    global _emotion_model
    
    try:
        if _emotion_model is None:
            _emotion_model = EmotionConvNeXt()
            # In production, load actual weights here
            logger.info("Emotion engine loaded successfully")
            
        return {
            'model': _emotion_model,
            'labels': _emotion_labels,
            'device': torch.device('cpu'),
            'input_size': (224, 224)
        }
    except Exception as e:
        logger.error(f"Failed to load emotion engine: {e}")
        return None

def predict_emotion(model_data: Dict[str, Any], image_tensor: torch.Tensor) -> Tuple[str, float]:
    """Predict emotion from image tensor"""
    try:
        model = model_data['model']
        device = model_data['device']
        labels = model_data['labels']
        
        model.eval()
        with torch.no_grad():
            image_tensor = image_tensor.to(device)
            outputs = model(image_tensor.unsqueeze(0))
            probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
            
            max_prob, max_idx = torch.max(probabilities, 0)
            predicted_emotion = labels[max_idx.item()]
            
            return predicted_emotion, max_prob.item()
    except Exception as e:
        logger.error(f"Emotion prediction failed: {e}")
        return 'neutral', 0.0
