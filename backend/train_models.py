#!/usr/bin/env python3
"""
Main Training Script for Diabetic Retinopathy Detection Models

Usage:
    python train_models.py --dataset data/aptos2019 --epochs 50 --batch-size 32
    python train_models.py --demo  # Use demo data
"""

import argparse
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import torchvision.transforms as transforms
from torchvision.datasets import ImageFolder
import logging
import os
from datetime import datetime
import json

from models.train import DRModelTrainer, DRDataset, create_demo_data

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Train Diabetic Retinopathy Detection Models',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Train with APTOS 2019 dataset:
    python train_models.py --dataset data/aptos2019 --epochs 50
  
  Train with demo data:
    python train_models.py --demo
  
  Train only EfficientNetB0:
    python train_models.py --dataset data/aptos2019 --model efficientnet
  
  Resume training:
    python train_models.py --dataset data/aptos2019 --resume saved_models/efficientnet_b0.pth
        """
    )
    
    parser.add_argument(
        '--dataset',
        type=str,
        default='data/aptos2019',
        help='Path to dataset directory (default: data/aptos2019)'
    )
    
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Use demo data instead of full dataset'
    )
    
    parser.add_argument(
        '--model',
        type=str,
        choices=['efficientnet', 'resnet50', 'both'],
        default='both',
        help='Which model(s) to train (default: both)'
    )
    
    parser.add_argument(
        '--epochs',
        type=int,
        default=50,
        help='Number of training epochs (default: 50)'
    )
    
    parser.add_argument(
        '--batch-size',
        type=int,
        default=32,
        help='Batch size (default: 32)'
    )
    
    parser.add_argument(
        '--learning-rate',
        type=float,
        default=0.001,
        help='Learning rate (default: 0.001)'
    )
    
    parser.add_argument(
        '--validation-split',
        type=float,
        default=0.2,
        help='Validation split ratio (default: 0.2)'
    )
    
    parser.add_argument(
        '--workers',
        type=int,
        default=4,
        help='Number of data loading workers (default: 4)'
    )
    
    parser.add_argument(
        '--gpu',
        action='store_true',
        help='Use GPU if available'
    )
    
    parser.add_argument(
        '--save-dir',
        type=str,
        default='saved_models',
        help='Directory to save models (default: saved_models)'
    )
    
    parser.add_argument(
        '--checkpoint',
        type=str,
        help='Path to checkpoint to resume training'
    )
    
    return parser.parse_args()

def create_data_loaders(dataset_path, batch_size, num_workers, use_demo=False):
    """Create training and validation dataloaders"""
    
    if use_demo:
        logger.info("Creating demo dataset...")
        create_demo_data('demo_data')
        dataset_path = 'demo_data'
    
    # Check dataset exists
    if not os.path.exists(dataset_path):
        logger.error(f"Dataset not found at {dataset_path}")
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")
    
    logger.info(f"Loading dataset from {dataset_path}")
    
    # Data transformations
    train_transforms = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.5),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.GaussianBlur(kernel_size=3, sigma=(0.1, 2.0)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    val_transforms = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    # Load full dataset
    full_dataset = ImageFolder(dataset_path, transform=train_transforms)
    
    # Calculate split indices
    dataset_size = len(full_dataset)
    val_size = int(dataset_size * 0.2)
    train_size = dataset_size - val_size
    
    from torch.utils.data import random_split
    train_dataset, val_dataset = random_split(
        full_dataset, 
        [train_size, val_size],
        generator=torch.Generator().manual_seed(42)
    )
    
    # Change validation transform
    val_dataset.dataset.transform = val_transforms
    
    # Create dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    logger.info(f"Training samples: {train_size}")
    logger.info(f"Validation samples: {val_size}")
    logger.info(f"Batch size: {batch_size}")
    
    return train_loader, val_loader

def main():
    """Main training function"""
    args = parse_arguments()
    
    # Setup logging
    logger.info("=" * 60)
    logger.info("Diabetic Retinopathy Detection Model Training")
    logger.info("=" * 60)
    logger.info(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Device
    if args.gpu and torch.cuda.is_available():
        device = torch.device('cuda')
        logger.info(f"Using GPU: {torch.cuda.get_device_name(0)}")
    else:
        device = torch.device('cpu')
        logger.info("Using CPU")
    
    # Create save directory
    os.makedirs(args.save_dir, exist_ok=True)
    
    # Create dataloaders
    train_loader, val_loader = create_data_loaders(
        args.dataset,
        args.batch_size,
        args.workers,
        use_demo=args.demo
    )
    
    # Initialize trainer
    trainer = DRModelTrainer(
        num_classes=5,
        device=device,
        batch_size=args.batch_size
    )
    
    # Training results
    results = {
        'timestamp': datetime.now().isoformat(),
        'args': vars(args),
        'models': {}
    }
    
    try:
        # Train EfficientNetB0
        if args.model in ['efficientnet', 'both']:
            logger.info("\n" + "=" * 60)
            logger.info("TRAINING EFFICIENTNETB0")
            logger.info("=" * 60)
            
            efficientnet_path = os.path.join(args.save_dir, 'efficientnet_b0.pth')
            accuracy = trainer.train_model(
                train_loader,
                val_loader,
                model_name='efficientnet',
                num_epochs=args.epochs,
                learning_rate=args.learning_rate,
                save_path=efficientnet_path
            )
            
            results['models']['efficientnet'] = {
                'path': efficientnet_path,
                'accuracy': float(accuracy)
            }
            
            logger.info(f"EfficientNetB0 Best Accuracy: {accuracy:.2f}%")
        
        # Train ResNet50
        if args.model in ['resnet50', 'both']:
            logger.info("\n" + "=" * 60)
            logger.info("TRAINING RESNET50")
            logger.info("=" * 60)
            
            resnet_path = os.path.join(args.save_dir, 'resnet50.pth')
            accuracy = trainer.train_model(
                train_loader,
                val_loader,
                model_name='resnet50',
                num_epochs=args.epochs,
                learning_rate=args.learning_rate,
                save_path=resnet_path
            )
            
            results['models']['resnet50'] = {
                'path': resnet_path,
                'accuracy': float(accuracy)
            }
            
            logger.info(f"ResNet50 Best Accuracy: {accuracy:.2f}%")
        
        # Save results
        results_path = os.path.join(args.save_dir, 'training_results.json')
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info("\n" + "=" * 60)
        logger.info("TRAINING COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Models saved to: {args.save_dir}")
        logger.info(f"Results saved to: {results_path}")
        logger.info(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Print summary
        logger.info("\nTraining Summary:")
        for model_name, model_results in results['models'].items():
            logger.info(f"  {model_name}: {model_results['accuracy']:.2f}% accuracy")
        
        # Check accuracy targets
        avg_accuracy = sum([m['accuracy'] for m in results['models'].values()]) / len(results['models'])
        logger.info(f"\nAverage Accuracy: {avg_accuracy:.2f}%")
        
        if avg_accuracy >= 85:
            logger.info("✅ Target accuracy (85%) ACHIEVED!")
        else:
            logger.warning(f"⚠️ Target accuracy not met. Current: {avg_accuracy:.2f}%")
        
    except KeyboardInterrupt:
        logger.info("\n⚠️ Training interrupted by user")
    except Exception as e:
        logger.error(f"❌ Training failed with error: {e}", exc_info=True)
        raise

if __name__ == '__main__':
    main()
