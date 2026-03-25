import numpy as np
import torch
import torchvision.models as models
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import os
import logging

logger = logging.getLogger(__name__)

class EnsembleDRPredictor:
    """
    Ensemble model combining EfficientNetB0 and ResNet50 for DR prediction
    """
    
    def __init__(self, efficientnet_path=None, resnet_path=None, device='cpu'):
        self.device = device
        self.efficientnet_model = None
        self.resnet_model = None
        self.efficientnet_path = efficientnet_path
        self.resnet_path = resnet_path
        self.num_classes = 5
        
        # Image preprocessing
        self.transforms = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        # Load models
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models"""
        try:
            # Load EfficientNetB0
            self.efficientnet_model = models.efficientnet_b0(pretrained=True)
            num_ftrs = self.efficientnet_model.classifier[1].in_features
            self.efficientnet_model.classifier[1] = torch.nn.Linear(num_ftrs, self.num_classes)
            
            # Load ResNet50
            self.resnet_model = models.resnet50(pretrained=True)
            num_ftrs = self.resnet_model.fc.in_features
            self.resnet_model.fc = torch.nn.Linear(num_ftrs, self.num_classes)
            
            # Move to device
            self.efficientnet_model = self.efficientnet_model.to(self.device)
            self.resnet_model = self.resnet_model.to(self.device)
            
            # Load saved weights if available
            if self.efficientnet_path and os.path.exists(self.efficientnet_path):
                try:
                    checkpoint = torch.load(self.efficientnet_path, map_location=self.device)
                    self.efficientnet_model.load_state_dict(checkpoint['model_state_dict'])
                    logger.info(f"Loaded EfficientNetB0 from {self.efficientnet_path}")
                except Exception as e:
                    logger.warning(f"Could not load EfficientNetB0 weights: {e}")
            
            if self.resnet_path and os.path.exists(self.resnet_path):
                try:
                    checkpoint = torch.load(self.resnet_path, map_location=self.device)
                    self.resnet_model.load_state_dict(checkpoint['model_state_dict'])
                    logger.info(f"Loaded ResNet50 from {self.resnet_path}")
                except Exception as e:
                    logger.warning(f"Could not load ResNet50 weights: {e}")
            
            # Set to evaluation mode
            self.efficientnet_model.eval()
            self.resnet_model.eval()
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            raise
    
    def preprocess_image(self, image_path):
        """Preprocess image for model input"""
        try:
            image = Image.open(image_path).convert('RGB')
            image_tensor = self.transforms(image).unsqueeze(0)
            return image_tensor.to(self.device)
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise
    
    def predict(self, image_path, confidence_threshold=0.5):
        """
        Make ensemble prediction
        
        Returns:
            {
                'prediction': class_id,
                'class_name': class_name,
                'confidence': float,
                'probabilities': dict,
                'ensemble_scores': dict
            }
        """
        try:
            # Preprocess image
            image_tensor = self.preprocess_image(image_path)
            
            with torch.no_grad():
                # Get predictions from both models
                efficientnet_output = self.efficientnet_model(image_tensor)
                resnet_output = self.resnet_model(image_tensor)
                
                # Convert to probabilities
                efficientnet_probs = F.softmax(efficientnet_output, dim=1)
                resnet_probs = F.softmax(resnet_output, dim=1)
                
                # Ensemble: weighted average (50-50)
                ensemble_probs = (efficientnet_probs + resnet_probs) / 2
                
                # Get predictions
                confidence, prediction = torch.max(ensemble_probs, 1)
                
                prediction_id = prediction.item()
                confidence_value = confidence.item()
                
                # Get top 3 predictions
                top_probs, top_indices = torch.topk(ensemble_probs[0], 3)
                
                class_names = {
                    0: "No DR",
                    1: "Mild",
                    2: "Moderate",
                    3: "Severe",
                    4: "Proliferative"
                }
                
                result = {
                    'prediction': prediction_id,
                    'class_name': class_names.get(prediction_id, "Unknown"),
                    'confidence': float(confidence_value),
                    'probabilities': {
                        class_names[i]: float(ensemble_probs[0][i].item())
                        for i in range(self.num_classes)
                    },
                    'ensemble_scores': {
                        'efficientnet': {
                            class_names[i]: float(efficientnet_probs[0][i].item())
                            for i in range(self.num_classes)
                        },
                        'resnet50': {
                            class_names[i]: float(resnet_probs[0][i].item())
                            for i in range(self.num_classes)
                        }
                    },
                    'severity_level': self._get_severity_description(prediction_id)
                }
                
                return result
                
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            raise
    
    def _get_severity_description(self, class_id):
        """Get detailed description of severity level"""
        descriptions = {
            0: "No signs of diabetic retinopathy detected",
            1: "Mild: Microaneurysms only",
            2: "Moderate: Microaneurysms with some hard exudates and retinal hemorrhages",
            3: "Severe: Extensive hemorrhages, microaneurysms, and venous beading",
            4: "Proliferative: Neovascularization or vitreous hemorrhage present"
        }
        return descriptions.get(class_id, "Unknown severity level")


def get_device():
    """Get available device (GPU or CPU)"""
    if torch.cuda.is_available():
        logger.info("Using GPU for predictions")
        return torch.device('cuda')
    else:
        logger.info("Using CPU for predictions")
        return torch.device('cpu')
