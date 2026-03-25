# Diabetic Retinopathy Detection System - Installation Guide

## Quick Setup

### Option 1: Automatic Setup (Recommended)

```bash
# Run quick setup script
python quickstart.py
```

This will:

- Create Python virtual environment
- Install all dependencies
- Download and setup demo data
- Verify installation

### Option 2: Manual Setup

#### Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

#### Frontend Setup

```bash
cd frontend
npm install
```

#### Create Demo Data (for testing)

```bash
cd backend
python -c "from models.train import create_demo_data; create_demo_data()"
```

## Running the Application

### Terminal 1: Backend

```bash
cd backend
python app.py
```

### Terminal 2: Frontend

```bash
cd frontend
npm start
```

### Terminal 3: Training (Optional - for model training)

```bash
cd backend
python train_models.py --demo  # Use demo data
# or
python train_models.py --dataset data/aptos2019 --epochs 50  # Use full dataset
```

## Testing

### Test Backend API

```bash
curl http://localhost:5000/api/health
curl http://localhost:5000/api/classes
```

### Test Frontend

Open http://localhost:3000 in browser

## Common Issues

### ModuleNotFoundError: No module named 'torch'

```bash
# Reinstall dependencies
pip install --upgrade torch torchvision
```

### npm: command not found

Install Node.js from https://nodejs.org/

### Port 5000 already in use

```bash
# Change port in backend/config.py or kill process using port 5000
```

## Full Dataset Training

1. Download APTOS 2019 from Kaggle
2. Extract to `backend/data/aptos2019/`
3. Run training:
    ```bash
    python train_models.py --dataset data/aptos2019 --epochs 50 --gpu
    ```

See DATASET_GUIDE.md for detailed instructions.
