import os

class Config:
    """Application configuration"""
    
    # Flask settings
    DEBUG = True
    TESTING = False
    
    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp', 'tiff'}
    
    # Model settings
    SAVED_MODELS_PATH = os.path.join(os.path.dirname(__file__), 'saved_models')
    
    # DR Severity Classes
    DR_CLASSES = {
        0: "No DR",
        1: "Mild",
        2: "Moderate",
        3: "Severe",
        4: "Proliferative"
    }
    
    # Model paths
    EFFICIENTNET_MODEL_PATH = os.path.join(SAVED_MODELS_PATH, 'efficientnet_b0.pth')
    RESNET_MODEL_PATH = os.path.join(SAVED_MODELS_PATH, 'resnet50.pth')
    
    # Server settings
    HOST = '0.0.0.0'
    PORT = 5000

# Ensure upload folder exists
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.SAVED_MODELS_PATH, exist_ok=True)
