# APTOS 2019 Dataset Setup Guide

Complete guide for downloading and preparing the APTOS 2019 Blindness Detection dataset.

## Dataset Overview

The **APTOS 2019 Blindness Detection** dataset is a large-scale collection of retinal fundus images annotated with diabetic retinopathy severity levels.

- **Total Images**: ~3,662 labeled images
- **Image Format**: JPEG
- **Resolution**: ~1024x768 to ~3136x2048 pixels
- **Classes**: 5 severity levels (0-4)
- **Source**: Kaggle Competition

## Step 1: Download Dataset

### Option A: From Kaggle (Recommended)

#### 1.1 Create Kaggle Account

- Visit https://www.kaggle.com
- Sign up or log in
- Go to https://www.kaggle.com/c/aptos2019-blindness-detection

#### 1.2 Accept Competition Rules

- Read and accept the competition rules
- Click "I Understand and Accept"

#### 1.3 Download Data

- Click "Data" tab
- Download all files (total ~5-10 GB)
    - `train_images.zip` (~5GB)
    - `test_images.zip`
    - `train.csv`

#### 1.4 Download Using Kaggle API (Advanced)

```bash
# Install kaggle API
pip install kaggle

# Download authentication token
# Go to https://www.kaggle.com/settings/account
# Click "Create New API Token" - saves kaggle.json
# Place kaggle.json in ~/.kaggle/

# Download dataset
kaggle competitions download -c aptos2019-blindness-detection
```

### Option B: Alternative Sources

- **Google Drive**: Search for "APTOS 2019 mirror"
- **Academic**: Contact your institution's data repository
- **Open Datasets**: Check if available on your cloud provider

## Step 2: Organize Dataset

### 2.1 Create Directory Structure

```bash
# Navigate to backend
cd backend

# Create data directory
mkdir -p data/aptos2019/train_images
mkdir -p data/aptos2019/test_images
```

### 2.2 Extract Downloaded Files

```bash
# Extract training images
unzip train_images.zip -d data/aptos2019/

# Extract test images (if downloaded)
unzip test_images.zip -d data/aptos2019/
```

### 2.3 Verify Structure

After extraction, directory should look like:

```
backend/data/aptos2019/
├── train_images/
│   ├── 0_no.jpg
│   ├── 1_no.jpg
│   ├── ...
│   └── (all JPEG files with ID_diagnosis format)
├── test_images/
│   ├── (test images)
└── train.csv          # Contains ID, diagnosis mappings
```

## Step 3: Organize by Class (Optional but Recommended)

### 3.1 Create Class Subdirectories

```bash
mkdir -p data/aptos2019/train_by_class/{0_No_DR,1_Mild,2_Moderate,3_Severe,4_Proliferative}
```

### 3.2 Organize Images by Class (Python Script)

Create file: `backend/organize_dataset.py`

```python
import os
import shutil
import pandas as pd

# Read train.csv
csv_path = 'data/aptos2019/train.csv'
df = pd.read_csv(csv_path)

# Class mapping
class_dirs = {
    0: '0_No_DR',
    1: '1_Mild',
    2: '2_Moderate',
    3: '3_Severe',
    4: '4_Proliferative'
}

# Create subdirectories
for class_dir in class_dirs.values():
    path = f'data/aptos2019/train_by_class/{class_dir}'
    os.makedirs(path, exist_ok=True)

# Move files to class directories
for idx, row in df.iterrows():
    image_id = row['id_code']
    diagnosis = row['diagnosis']

    src = f'data/aptos2019/train_images/{image_id}.png'
    dst_dir = f'data/aptos2019/train_by_class/{class_dirs[diagnosis]}/'
    dst = f'{dst_dir}{image_id}.png'

    if os.path.exists(src):
        shutil.copy(src, dst)
        print(f'Copied {image_id} to {class_dirs[diagnosis]}')

print('Dataset organization complete!')
```

Run:

```bash
python organize_dataset.py
```

## Step 4: Data Analysis

### 4.1 Check Class Distribution

Create file: `backend/analyze_dataset.py`

```python
import os
import pandas as pd
from collections import Counter

# Read CSV
df = pd.read_csv('data/aptos2019/train.csv')

# Count by class
class_counts = Counter(df['diagnosis'])

class_names = {
    0: 'No DR',
    1: 'Mild',
    2: 'Moderate',
    3: 'Severe',
    4: 'Proliferative'
}

print("Dataset Class Distribution:")
print("=" * 50)
for class_id, count in sorted(class_counts.items()):
    percentage = (count / len(df)) * 100
    print(f"{class_names[class_id]:15} | {count:4} images | {percentage:5.2f}%")

print("=" * 50)
print(f"Total Images: {len(df)}")
```

Run:

```bash
python analyze_dataset.py
```

Expected output:

```
Dataset Class Distribution:
==================================================
No DR          | 1805 images | 51.80%
Mild           |  370 images | 10.60%
Moderate       |  999 images | 28.60%
Severe         |  193 images |  5.53%
Proliferative  |  295 images |  8.47%
==================================================
Total Images: 3662
```

## Step 5: Data Preprocessing

### 5.1 Image Quality Checks

Create file: `backend/check_images.py`

```python
import os
from PIL import Image
import cv2
import numpy as np

def check_image_quality(image_path):
    """Check if image is valid and get statistics"""
    try:
        # Open with PIL
        img = Image.open(image_path)

        # Convert to numpy array
        img_array = np.array(img)

        # Get statistics
        return {
            'valid': True,
            'shape': img_array.shape,
            'dtype': str(img_array.dtype),
            'size_mb': os.path.getsize(image_path) / (1024 * 1024)
        }
    except Exception as e:
        return {'valid': False, 'error': str(e)}

# Check all training images
train_dir = 'data/aptos2019/train_images'
corrupted = []

for filename in os.listdir(train_dir):
    if filename.endswith('.png'):
        filepath = os.path.join(train_dir, filename)
        result = check_image_quality(filepath)
        if not result['valid']:
            corrupted.append(filename)
            print(f"⚠️ Corrupted: {filename}")

print(f"\nTotal corrupted images: {len(corrupted)}")
```

Run:

```bash
python check_images.py
```

### 5.2 Remove Black Borders (Optional Enhancement)

Create file: `backend/preprocess_images.py`

```python
import cv2
import numpy as np
import os
from pathlib import Path

def remove_black_borders(image_path, output_path=None):
    """Remove black borders from retinal image"""
    img = cv2.imread(image_path)

    if img is None:
        return False

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Create circular mask
    h, w = gray.shape
    center = (w // 2, h // 2)
    radius = min(w, h) // 2 - 10

    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.circle(mask, center, radius, 255, -1)

    # Apply mask
    result = cv2.bitwise_and(img, img, mask=mask)

    # Save if output path provided
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, result)

    return True

# Process all images
input_dir = 'data/aptos2019/train_images'
output_dir = 'data/aptos2019/train_images_processed'

for filename in os.listdir(input_dir):
    if filename.endswith('.png'):
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)

        if remove_black_borders(input_path, output_path):
            print(f"✓ Processed: {filename}")

print("Preprocessing complete!")
```

## Step 6: Create Train/Validation/Test Split

Create file: `backend/create_splits.py`

```python
import os
import shutil
import random
from sklearn.model_selection import train_test_split
import pandas as pd

# Read annotations
df = pd.read_csv('data/aptos2019/train.csv')

# Create split directories
for split in ['train', 'val', 'test']:
    for class_id in range(5):
        os.makedirs(f'data/aptos2019/{split}/class_{class_id}', exist_ok=True)

# 70% train, 15% val, 15% test
train_ids, temp_ids = train_test_split(df['id_code'].values, test_size=0.3,
                                        random_state=42)
val_ids, test_ids = train_test_split(temp_ids, test_size=0.5,
                                     random_state=42)

# Create mapping
splits = {
    'train': set(train_ids),
    'val': set(val_ids),
    'test': set(test_ids)
}

# Move images
source_dir = 'data/aptos2019/train_images'
df_dict = dict(zip(df['id_code'], df['diagnosis']))

for filename in os.listdir(source_dir):
    if filename.endswith('.png'):
        image_id = filename.replace('.png', '')
        if image_id in df_dict:
            class_id = df_dict[image_id]

            for split, ids in splits.items():
                if image_id in ids:
                    src = os.path.join(source_dir, filename)
                    dst = f'data/aptos2019/{split}/class_{class_id}/{filename}'
                    shutil.copy(src, dst)
                    break

print("Dataset split complete!")
print(f"Train: {len(train_ids)}")
print(f"Val: {len(val_ids)}")
print(f"Test: {len(test_ids)}")
```

## Step 7: Verify Dataset Setup

### 7.1 Verify Directory Structure

```bash
# Windows
dir /s backend\data\aptos2019\

# Linux/macOS
find backend/data/aptos2019 -type d
```

Expected structure:

```
data/aptos2019/
├── train_images/          # All training images
├── test_images/           # Test images (optional)
├── train_by_class/        # Organized by class
├── train/                 # Training split
├── val/                   # Validation split
├── test/                  # Test split
└── train.csv              # Annotations
```

### 7.2 Quick Statistics

```bash
cd backend

# Count total images
find data/aptos2019/train_images -name "*.png" | wc -l

# List class breakdown
du -sh data/aptos2019/train_by_class/*/
```

## Step 8: Training the Models

Now that dataset is ready, train models:

Create file: `backend/train_models.py`

```python
import torch
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder
import torchvision.transforms as transforms
from models.train import DRModelTrainer

# Setup device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Using device: {device}")

# Data transforms
train_transforms = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.2, contrast=0.2),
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

# Load datasets
train_dataset = ImageFolder('data/aptos2019/train_by_class/',
                           transform=train_transforms)
val_dataset = ImageFolder('data/aptos2019/train_by_class/',
                         transform=val_transforms)

# Create dataloaders
train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True, num_workers=4)
val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False, num_workers=4)

# Initialize trainer
trainer = DRModelTrainer(num_classes=5, device=device, batch_size=32)

# Train EfficientNetB0
print("\nTraining EfficientNetB0...")
trainer.train_model(
    train_loader, val_loader,
    model_name='efficientnet',
    num_epochs=50,
    learning_rate=0.0001,
    save_path='saved_models/efficientnet_b0.pth'
)

# Train ResNet50
print("\nTraining ResNet50...")
trainer.train_model(
    train_loader, val_loader,
    model_name='resnet50',
    num_epochs=50,
    learning_rate=0.0001,
    save_path='saved_models/resnet50.pth'
)

print("Training complete!")
```

Run:

```bash
python train_models.py
```

## Data Privacy & Ethics

- The APTOS 2019 dataset contains real patient data
- Always handle data according to local privacy regulations (HIPAA, GDPR, etc.)
- Use only for medical research purposes
- Do not share or republish patient data

## Dataset Size Considerations

| Scenario     | Space    | Time      | GPU         |
| ------------ | -------- | --------- | ----------- |
| Demo         | 50 MB    | < 1 min   | Not needed  |
| Full APTOS   | 5-10 GB  | 30-60 min | Recommended |
| Custom Large | Variable | Variable  | Recommended |

## Troubleshooting

### Issue: Not enough disk space

**Solution**:

- Use external drive: `md data && mklink /D data E:\data`
- Download to external drive first

### Issue: Slow download

**Solution**:

- Use VPN or proxy
- Try downloading in smaller batches
- Split the CSV and download images separately

### Issue: Corrupted ZIP file

**Solution**:

- Re-download the file
- Use 7-Zip instead of built-in extractor
- Check MD5 hash if provided

### Issue: Images not found after extraction

**Solution**:

- Check file extensions (.png vs .jpg)
- Verify in train.csv for correct filenames
- Check case sensitivity on Linux

## References

- **Kaggle Competition**: https://www.kaggle.com/c/aptos2019-blindness-detection
- **Dataset Paper**: https://arxiv.org/abs/1908.03992
- **Challenge Details**: https://www.kaggle.com/c/aptos2019-blindness-detection/overview

---

**Last Updated**: March 2026  
**Version**: 1.0.0
