# Model Training Guide

Complete guide for training EfficientNetB0 and ResNet50 models for diabetic retinopathy detection.

## Overview

This guide covers:

- Quick start with demo data
- Full training with APTOS 2019 dataset
- Hyperparameter tuning
- Monitoring training progress
- Achieving >85% accuracy

## Quick Start with Demo Data

### 1.1 Create Demo Dataset

```bash
cd backend
python -c "from models.train import create_demo_data; create_demo_data()"
```

This creates sample retinal images in `backend/demo_data/`

### 1.2 Train Models with Demo Data

```bash
cd backend
python train_models.py --demo --epochs 10
```

**Expected time**: 2-5 minutes (CPU) or <1 minute (GPU)

### 1.3 Check Results

Models will be saved to `backend/saved_models/`:

- `efficientnet_b0.pth`
- `resnet50.pth`
- `training_results.json`

## Full Training with APTOS 2019 Dataset

### Step 1: Prepare Dataset

See [DATASET_GUIDE.md](DATASET_GUIDE.md) for:

- Downloading APTOS 2019 from Kaggle
- Organizing images by class
- Data validation

Expected structure:

```
backend/data/aptos2019/train_by_class/
├── 0_No_DR/           (1805 images)
├── 1_Mild/            (370 images)
├── 2_Moderate/        (999 images)
├── 3_Severe/          (193 images)
└── 4_Proliferative/   (295 images)
```

### Step 2: Basic Training

```bash
cd backend
python train_models.py --dataset data/aptos2019/train_by_class \
                       --epochs 50 \
                       --batch-size 32 \
                       --learning-rate 0.001
```

**Expected time**:

- CPU: 8-16 hours
- GPU: 1-3 hours

### Step 3: GPU Acceleration (Optional but Recommended)

If you have NVIDIA GPU:

```bash
python train_models.py --dataset data/aptos2019/train_by_class \
                       --epochs 50 \
                       --batch-size 32 \
                       --learning-rate 0.001 \
                       --gpu
```

**Performance improvement**: ~5-10x faster with GPU

## Advanced Training Options

### Training with Custom Batch Size

```bash
python train_models.py --dataset data/aptos2019/train_by_class \
                       --batch-size 64 \
                       --epochs 50
```

**Batch size guidelines**:

- 16-32: Better for limited GPU memory
- 32-64: Standard for training
- 64-128: For powerful GPUs with plenty of VRAM

### Different Learning Rates

```bash
# Conservative (slower but more stable)
python train_models.py --dataset data/aptos2019/train_by_class \
                       --learning-rate 0.0001

# Aggressive (faster but riskier)
python train_models.py --dataset data/aptos2019/train_by_class \
                       --learning-rate 0.01
```

**Learning rate tips**:

- Start with 0.001
- Reduce by 10x if loss doesn't decrease
- Increase by 2x if training is too slow

### Train Only One Model

```bash
# Train only EfficientNetB0
python train_models.py --dataset data/aptos2019/train_by_class \
                       --model efficientnet \
                       --epochs 50

# Train only ResNet50
python train_models.py --dataset data/aptos2019/train_by_class \
                       --model resnet50 \
                       --epochs 50
```

### Adjust Number of Workers

```bash
# More workers = faster data loading (if you have CPU cores)
python train_models.py --dataset data/aptos2019/train_by_class \
                       --workers 8 \
                       --epochs 50
```

**Worker guidelines**:

- Default: 4
- Set to number of CPU cores for optimal performance
- Windows: Use 0 for compatibility issues

## Monitoring Training Progress

### 1. Watch Console Output

Real-time loss and accuracy:

```
[efficientnet] Epoch 1/50 | Train Loss: 1.8234 | Train Acc: 32.45% | Val Loss: 1.6234 | Val Acc: 38.23%
[efficientnet] Epoch 2/50 | Train Loss: 1.5234 | Train Acc: 42.12% | Val Loss: 1.4234 | Val Acc: 44.67%
```

### 2. Check GPU Usage

In separate terminal:

```bash
# NVIDIA GPU monitoring
nvidia-smi -l 1  # Refresh every second

# or continuous monitoring
watch -n 1 nvidia-smi
```

### 3. Training Log File

Training progress saved to `training.log`:

```bash
tail -f training.log  # Follow log in real-time
```

## Interpreting Results

### Training Metrics

```json
{
    "timestamp": "2026-03-25T10:30:00",
    "models": {
        "efficientnet": {
            "accuracy": 84.5,
            "path": "saved_models/efficientnet_b0.pth"
        },
        "resnet50": {
            "accuracy": 86.2,
            "path": "saved_models/resnet50.pth"
        }
    }
}
```

### Expected Accuracies

| Model          | Expected Accuracy | Training Time    |
| -------------- | ----------------- | ---------------- |
| EfficientNetB0 | 83-86%            | 1-2 hours        |
| ResNet50       | 84-87%            | 2-3 hours        |
| Ensemble       | 85-88%            | N/A (uses above) |

**Target**: >85% average accuracy

## Troubleshooting Training

### Issue 1: Out of Memory (OOM)

**Error**: `CUDA out of memory`

**Solutions**:

```bash
# Reduce batch size
python train_models.py ... --batch-size 16

# Use CPU instead (slower)
python train_models.py ... # (remove --gpu flag)

# Use smaller model
python train_models.py ... --model efficientnet
```

### Issue 2: Slow Training

**Causes & Solutions**:

```bash
# Check GPU usage
nvidia-smi

# Increase workers
python train_models.py ... --workers 8

# Increase batch size (if memory allows)
python train_models.py ... --batch-size 64

# Move to GPU
python train_models.py ... --gpu
```

### Issue 3: Validation Accuracy Not Improving

**Possible causes**:

1. Learning rate too high/low
2. Dataset imbalance
3. Model not initialized properly

**Solutions**:

```bash
# Lower learning rate
python train_models.py ... --learning-rate 0.0001

# Try higher initial learning rate
python train_models.py ... --learning-rate 0.01
```

### Issue 4: Training Stuck at Same Accuracy

**Solution**:

```bash
# Early stopping is working (normal behavior)
# Or restart with different hyperparameters:
python train_models.py ... --learning-rate 0.0005 --epochs 100
```

## Advanced Customization

### Custom Training Script

Create `backend/custom_train.py`:

```python
import torch
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder
import torchvision.transforms as transforms
from models.train import DRModelTrainer

# Custom settings
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
trainer = DRModelTrainer(device=device)

# Custom transforms with augmentation
transforms_custom = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomAffine(degrees=30, translate=(0.1, 0.1)),
    transforms.RandomPerspective(p=0.5),
    transforms.GaussianBlur(kernel_size=5),
    transforms.RandomAutocontrast(p=0.5),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# Load data
train_data = ImageFolder('data/aptos2019/train_by_class', transform=transforms_custom)
train_loader = DataLoader(train_data, batch_size=32, shuffle=True, num_workers=4)

# Train
trainer.train_model(
    train_loader, train_loader,
    model_name='resnet50',
    num_epochs=100,
    learning_rate=0.0005,
    save_path='saved_models/resnet50_custom.pth'
)
```

Run:

```bash
python custom_train.py
```

## Transfer Learning Tips

Models are pre-trained on ImageNet, which helps with:

- Faster convergence
- Better accuracy with limited data
- Better generalization

To fine-tune effectively:

1. Start with lower learning rate (0.0001)
2. Train for more epochs (50-100)
3. Use data augmentation
4. Monitor validation accuracy

## Data Augmentation

The training script includes:

- Random horizontal/vertical flips
- Random rotation (±20°)
- Color jitter (brightness, contrast, saturation)
- Gaussian blur

For better results, you can add:

- Random affine transformations
- Random perspective
- Mixup or cutmix
- SpecAugment

## Validation Strategy

Current validation approach:

1. 80/20 train-val split
2. Validation done after each epoch
3. Best model saved based on validation accuracy
4. Early stopping if accuracy doesn't improve for 10 epochs

## Performance Optimization

### To reach >85% accuracy:

1. **Use GPU** (5-10x faster)

    ```bash
    python train_models.py --gpu
    ```

2. **Increase epochs** (50-100)

    ```bash
    python train_models.py --epochs 100
    ```

3. **Use ensemble** (models combined give better results)
    - Both models trained automatically

4. **Data augmentation** (better generalization)
    - Already enabled in training script

5. **Proper hyperparameters**
    - Learning rate: 0.0001-0.001
    - Batch size: 32-64
    - Epochs: 50-100

## Resuming Training

To resume from checkpoint:

```bash
python train_models.py --dataset data/aptos2019/train_by_class \
                       --checkpoint saved_models/efficientnet_b0.pth
```

## Testing Trained Models

After training, test predictions:

```bash
# Start backend
python app.py

# In another terminal, test API
curl -X POST -F "file=@test_image.jpg" http://localhost:5000/api/predict

# Or use test system
python ../test_system.py
```

## Saving Best Models

Models are automatically saved to `backend/saved_models/`:

- `efficientnet_b0.pth` - Best EfficientNetB0 checkpoint
- `resnet50.pth` - Best ResNet50 checkpoint
- `training_results.json` - Training metrics

## Next Steps

1. ✅ Train models with demo or full dataset
2. ✅ Monitor training progress
3. ✅ Achieve >85% accuracy target
4. ✅ Test with `test_system.py`
5. ✅ Deploy to production

---

## FAQ

**Q: How long does training take?**
A: Demo data: 2-5 min. Full data: 1-3 hours (GPU) or 8-16 hours (CPU)

**Q: Can I train on my laptop?**
A: Yes! CPU training works, but GPU is recommended for speed.

**Q: What accuracy should I expect?**
A: With APTOS 2019: 84-87% per model, 85-88% ensemble.

**Q: Can I use my own dataset?**
A: Yes! Organize by class in folders and point to the path.

**Q: How do I improve accuracy?**
A: More data, more epochs, better hyperparameters, data augmentation.

---

**Last Updated**: March 2026  
**Version**: 1.0.0
