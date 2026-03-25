import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import torchvision.models as models
import torchvision.transforms as transforms
from torchvision.datasets import ImageFolder
import numpy as np
import os
import logging
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from PIL import Image
import cv2

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class DRDataset(Dataset):
    """Custom Dataset for DR images"""
    
    def __init__(self, image_paths, labels, transform=None):
        self.image_paths = image_paths
        self.labels = labels
        self.transform = transform
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        image_path = self.image_paths[idx]
        label = self.labels[idx]
        
        # Load image
        image = Image.open(image_path).convert('RGB')
        
        # Apply circle mask to remove black borders (typical for retinal images)
        image = self._apply_circle_mask(image)
        
        if self.transform:
            image = self.transform(image)
        
        return image, label
    
    def _apply_circle_mask(self, image):
        """Apply circular mask to retinal image"""
        img_array = np.array(image)
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        # Create circular mask
        h, w = gray.shape
        center = (w // 2, h // 2)
        radius = min(w, h) // 2 - 10
        
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.circle(mask, center, radius, 255, -1)
        
        # Apply mask
        if len(img_array.shape) == 3:
            for i in range(3):
                img_array[:, :, i] = img_array[:, :, i] * (mask // 255)
        
        return Image.fromarray(img_array)

class DRModelTrainer:
    """Trainer for DR detection models"""
    
    def __init__(self, num_classes=5, device='cpu', batch_size=32):
        self.num_classes = num_classes
        self.device = device
        self.batch_size = batch_size
        self.best_accuracies = {'efficientnet': 0.0, 'resnet50': 0.0}
    
    def create_efficientnet_model(self):
        """Create EfficientNetB0 model"""
        model = models.efficientnet_b0(pretrained=True)
        num_ftrs = model.classifier[1].in_features
        model.classifier[1] = nn.Linear(num_ftrs, self.num_classes)
        return model.to(self.device)
    
    def create_resnet50_model(self):
        """Create ResNet50 model"""
        model = models.resnet50(pretrained=True)
        num_ftrs = model.fc.in_features
        model.fc = nn.Linear(num_ftrs, self.num_classes)
        return model.to(self.device)
    
    def train_epoch(self, model, dataloader, criterion, optimizer):
        """Train for one epoch"""
        model.train()
        total_loss = 0.0
        correct = 0
        total = 0
        
        for images, labels in dataloader:
            images = images.to(self.device)
            labels = labels.to(self.device)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
        
        epoch_loss = total_loss / len(dataloader)
        epoch_accuracy = 100 * correct / total
        
        return epoch_loss, epoch_accuracy
    
    def validate(self, model, dataloader, criterion):
        """Validate model"""
        model.eval()
        total_loss = 0.0
        correct = 0
        total = 0
        predictions = []
        targets = []
        
        with torch.no_grad():
            for images, labels in dataloader:
                images = images.to(self.device)
                labels = labels.to(self.device)
                
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                total_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
                
                predictions.extend(predicted.cpu().numpy())
                targets.extend(labels.cpu().numpy())
        
        epoch_loss = total_loss / len(dataloader)
        epoch_accuracy = 100 * correct / total
        
        return epoch_loss, epoch_accuracy, predictions, targets
    
    def train_model(self, train_loader, val_loader, model_name='resnet50', 
                    num_epochs=50, learning_rate=0.001, save_path=None):
        """Train a model"""
        
        # Create model
        if model_name == 'efficientnet':
            model = self.create_efficientnet_model()
        elif model_name == 'resnet50':
            model = self.create_resnet50_model()
        else:
            raise ValueError(f"Unknown model: {model_name}")
        
        # Loss and optimizer
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='max', factor=0.5, patience=3, verbose=True
        )
        
        best_val_acc = 0.0
        patience_counter = 0
        max_patience = 10
        
        logger.info(f"Starting training for {model_name}")
        
        for epoch in range(num_epochs):
            # Train
            train_loss, train_acc = self.train_epoch(model, train_loader, criterion, optimizer)
            
            # Validate
            val_loss, val_acc, _, _ = self.validate(model, val_loader, criterion)
            
            logger.info(f"[{model_name}] Epoch {epoch+1}/{num_epochs} | "
                       f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}% | "
                       f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.2f}%")
            
            # Learning rate scheduling
            scheduler.step(val_acc)
            
            # Save best model
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                patience_counter = 0
                
                if save_path:
                    os.makedirs(os.path.dirname(save_path), exist_ok=True)
                    torch.save({
                        'epoch': epoch,
                        'model_state_dict': model.state_dict(),
                        'optimizer_state_dict': optimizer.state_dict(),
                        'accuracy': val_acc,
                        'loss': val_loss
                    }, save_path)
                    logger.info(f"Model saved with accuracy: {val_acc:.2f}%")
            else:
                patience_counter += 1
                if patience_counter >= max_patience:
                    logger.info(f"Early stopping at epoch {epoch+1}")
                    break
        
        self.best_accuracies[model_name] = best_val_acc
        logger.info(f"Training completed for {model_name}. Best accuracy: {best_val_acc:.2f}%")
        
        return model, best_val_acc
    
    def evaluate_model(self, model, test_loader):
        """Evaluate model on test set"""
        criterion = nn.CrossEntropyLoss()
        test_loss, test_acc, predictions, targets = self.validate(model, test_loader, criterion)
        
        logger.info(f"Test Accuracy: {test_acc:.2f}%")
        logger.info("\nClassification Report:")
        logger.info(classification_report(targets, predictions, 
                                         target_names=['No DR', 'Mild', 'Moderate', 'Severe', 'Proliferative']))
        
        return test_acc

def create_demo_data(output_dir='demo_data'):
    """
    Create dummy retinal images for testing without full dataset
    This is useful for testing the pipeline before downloading full dataset
    """
    import numpy as np
    from PIL import Image
    import os
    
    os.makedirs(output_dir, exist_ok=True)
    
    classes = ['No_DR', 'Mild', 'Moderate', 'Severe', 'Proliferative']
    images_per_class = 10
    
    for class_name in classes:
        class_dir = os.path.join(output_dir, class_name)
        os.makedirs(class_dir, exist_ok=True)
        
        for i in range(images_per_class):
            # Create random retinal-like image
            img = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            
            # Add some circular structure to make it look like retina
            center = (112, 112)
            radius = 100
            for x in range(224):
                for y in range(224):
                    dist = np.sqrt((x - center[0])**2 + (y - center[1])**2)
                    if dist > radius:
                        img[y, x] = (0, 0, 0)
            
            # Save image
            Image.fromarray(img).save(os.path.join(class_dir, f'{class_name}_{i}.jpg'))
    
    logger.info(f"Demo data created in {output_dir}")

if __name__ == '__main__':
    logger.info("DR Model Training Module")
    logger.info("Use this module to train EfficientNetB0 and ResNet50 models")
