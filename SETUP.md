# Setup Instructions - Diabetic Retinopathy Detection System

Complete step-by-step setup guide for the DR Detection System.

## Prerequisites

### System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.8 or higher
- **Node.js**: 14 or higher
- **RAM**: 8GB minimum (16GB recommended)
- **GPU**: Optional but recommended (NVIDIA GPU with CUDA)

### Check Your System

**Python Version**

```bash
python --version
```

**Node.js Version**

```bash
node --version
npm --version
```

## Step 1: Backend Setup

### 1.1 Navigate to Backend Directory

```bash
cd backend
```

### 1.2 Create Virtual Environment

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### 1.3 Upgrade pip

```bash
pip install --upgrade pip
```

### 1.4 Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:

- Flask (API framework)
- PyTorch (Deep learning)
- TorchVision (Computer vision)
- OpenCV (Image processing)
- NumPy, Pillow, scikit-learn

**Installation Time**: 5-15 minutes depending on internet speed

### 1.5 Verify Installation

```bash
python -c "import torch; print(f'PyTorch version: {torch.__version__}')"
python -c "import flask; print(f'Flask version: {flask.__version__}')"
```

## Step 2: Frontend Setup

### 2.1 Navigate to Frontend Directory

```bash
cd ../frontend
```

### 2.2 Install Node Dependencies

```bash
npm install
```

**Installation Time**: 3-10 minutes

### 2.3 Verify Installation

```bash
npm --version
```

## Step 3: Prepare Dataset

### Option A: Using APTOS 2019 Dataset (Recommended)

See [DATASET_GUIDE.md](DATASET_GUIDE.md) for detailed instructions.

**Quick Steps**:

1. Download from Kaggle: https://www.kaggle.com/c/aptos2019-blindness-detection
2. Extract dataset to `backend/data/aptos2019/`
3. Organize as:
    ```
    backend/data/aptos2019/
    ├── train_images/
    │   ├── 0_No_DR/
    │   ├── 1_Mild/
    │   ├── 2_Moderate/
    │   ├── 3_Severe/
    │   └── 4_Proliferative/
    └── test_images/
    ```

### Option B: Using Demo Data (For Testing)

```bash
cd backend
python -c "from models.train import create_demo_data; create_demo_data('demo_data')"
```

This creates sample retinal images for testing.

## Step 4: Train Models (Optional)

If you want to train models on your dataset:

```bash
cd backend
python -c "
from models.train import DRModelTrainer
from torch.utils.data import DataLoader
import torch

trainer = DRModelTrainer(num_classes=5, device='cuda' if torch.cuda.is_available() else 'cpu')
# Add your training code here
print('Trainer initialized successfully')
"
```

See [DATASET_GUIDE.md](DATASET_GUIDE.md) for detailed training instructions.

## Step 5: Start the Application

### Terminal 1: Start Backend Server

```bash
cd backend
python app.py
```

Expected output:

```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

### Terminal 2: Start Frontend Development Server

Open a new terminal and run:

```bash
cd frontend
npm start
```

Expected output:

```
Compiled successfully!
You can now view dr-detection-frontend in the browser at http://localhost:3000
```

### 5.1 Access the Application

- **Frontend**: http://localhost:3000
- **API Health**: http://localhost:5000/api/health
- **API Info**: http://localhost:5000/api/info

## Step 6: Test the System

### Test 1: Check Health Status

```bash
curl http://localhost:5000/api/health
```

Expected response:

```json
{
    "status": "ok",
    "message": "Server is running",
    "models_ready": false
}
```

### Test 2: Get Available Classes

```bash
curl http://localhost:5000/api/classes
```

### Test 3: Test with Sample Image

1. Go to http://localhost:3000
2. Upload a retinal image
3. Check the prediction results

## Troubleshooting

### Issue 1: Port Already in Use

**Error**: `Address already in use`

**Solution**:

```bash
# Find process using port 5000
# Windows
netstat -ano | findstr :5000

# Kill process
taskkill /PID <PID> /F

# Or change port in config.py
```

### Issue 2: PyTorch Installation Fails

**Solution**: Install CPU version first

```bash
pip install torch torchvision -f https://download.pytorch.org/whl/cpu/torch_stable.html
```

### Issue 3: CUDA Not Found

**Solution**: If you have GPU, install CUDA-enabled PyTorch

```bash
# Remove current torch
pip uninstall torch torchvision

# Install GPU version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Issue 4: npm install Fails

**Solution**:

```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules
rm -r node_modules
rm package-lock.json

# Reinstall
npm install
```

### Issue 5: Models Not Loading

**Solution**:

```bash
# Create saved_models directory
mkdir backend/saved_models

# Check config.py for correct paths
```

### Issue 6: CORS Error in Browser Console

**Error**: `Access to XMLHttpRequest has been blocked by CORS policy`

**Solution**:

- Verify Flask-CORS is installed: `pip install Flask-CORS`
- Restart backend server
- Clear browser cache

### Issue 7: Out of Memory Error

**Solution**:

- Reduce batch size in config.py
- Use CPU instead of GPU
- Close other applications

## GPU Setup (Optional)

### NVIDIA GPU Users

1. **Install CUDA Toolkit**: https://developer.nvidia.com/cuda-downloads
2. **Install cuDNN**: https://developer.nvidia.com/cudnn
3. **Verify CUDA**:
    ```bash
    python -c "import torch; print(torch.cuda.is_available())"
    ```

### Check GPU Usage During Inference

```bash
# Open another terminal and monitor
nvidia-smi -l 1  # Refresh every 1 second
```

## Production Deployment

### For Local Network Access

1. **Edit backend/config.py**:

    ```python
    HOST = '0.0.0.0'  # Listen on all interfaces
    PORT = 5000
    ```

2. **Find your machine IP**:

    ```bash
    # Windows
    ipconfig

    # macOS/Linux
    ifconfig
    ```

3. **Access from other machine**: `http://<your-ip>:3000`

### For Cloud Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for Docker and cloud setup instructions.

## Update Dependencies

```bash
# Backend
pip install --upgrade -r backend/requirements.txt

# Frontend
npm update
```

## Performance Tuning

### Speed Improvements

1. **GPU Acceleration**: Ensure CUDA is properly installed
2. **Model Quantization**: Pre-trained models use FP32, can optimize with INT8
3. **Batch Processing**: Use `/api/batch-predict` for multiple images

### Memory Optimization

1. **Reduce Image Size**: Modify transforms in model_loader.py
2. **Lower Batch Size**: Edit config.py
3. **Use CPU**: Explicitly set device to CPU if GPU memory is limited

## Getting Help

1. **Check logs**: Both frontend and backend produce console logs
2. **Common issues**: See "Troubleshooting" section
3. **API testing**: Use Postman or curl to test endpoints
4. **Browser console**: Press F12 to see JavaScript errors

## Next Steps

1. ✅ Complete setup
2. ✅ Test with sample images
3. 📊 Train with your dataset (see DATASET_GUIDE.md)
4. 🚀 Deploy to production (see DEPLOYMENT.md)

---

**Last Updated**: March 2026  
**Version**: 1.0.0
