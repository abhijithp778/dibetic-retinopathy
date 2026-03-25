# REST API Documentation

## Base URL
```
http://localhost:5000
```

## Endpoints

### 1. Health Check
Check if server is running and models are loaded.

**Endpoint**: `GET /api/health`

**Response**:
```json
{
  "status": "ok",
  "message": "Server is running",
  "models_ready": true
}
```

**Status Codes**:
- `200`: Server is running
- `500`: Server error

---

### 2. Get Classes
Get list of available DR severity classes.

**Endpoint**: `GET /api/classes`

**Response**:
```json
{
  "classes": {
    "0": "No DR",
    "1": "Mild",
    "2": "Moderate",
    "3": "Severe",
    "4": "Proliferative"
  },
  "total_classes": 5
}
```

---

### 3. Get Application Info
Get detailed application information.

**Endpoint**: `GET /api/info`

**Response**:
```json
{
  "name": "Diabetic Retinopathy Detection System",
  "version": "1.0.0",
  "models": ["EfficientNetB0", "ResNet50"],
  "ensemble_method": "Weighted Average (50-50)",
  "num_classes": 5,
  "classes": {
    "0": "No DR",
    "1": "Mild",
    "2": "Moderate",
    "3": "Severe",
    "4": "Proliferative"
  },
  "max_file_size_mb": 16,
  "allowed_formats": ["jpg", "jpeg", "png", "bmp", "tiff"]
}
```

---

### 4. Single Image Prediction
Upload and predict DR severity for a single retinal image.

**Endpoint**: `POST /api/predict`

**Headers**:
```
Content-Type: multipart/form-data
```

**Body Parameters**:
- `file` (required): Retinal fundus image file

**Example Request**:
```bash
curl -X POST -F "file=@image.jpg" http://localhost:5000/api/predict
```

**Response** (200 OK):
```json
{
  "prediction": 0,
  "class_name": "No DR",
  "confidence": 0.9523,
  "probabilities": {
    "No DR": 0.9523,
    "Mild": 0.0342,
    "Moderate": 0.0098,
    "Severe": 0.0028,
    "Proliferative": 0.0009
  },
  "severity_level": "No signs of diabetic retinopathy detected",
  "ensemble_scores": {
    "efficientnet": {
      "No DR": 0.9612,
      "Mild": 0.0245,
      "Moderate": 0.0087,
      "Severe": 0.0041,
      "Proliferative": 0.0015
    },
    "resnet50": {
      "No DR": 0.9434,
      "Mild": 0.0439,
      "Moderate": 0.0109,
      "Severe": 0.0015,
      "Proliferative": 0.0003
    }
  },
  "file": "image.jpg",
  "status": "success"
}
```

**Error Response** (400 Bad Request):
```json
{
  "error": "File type not allowed. Allowed types: jpg, jpeg, png, bmp, tiff",
  "status": "error"
}
```

**Error Response** (503 Service Unavailable - Models not loaded):
```json
{
  "error": "Models not yet loaded. Please train models first.",
  "status": "error"
}
```

**Status Codes**:
- `200`: Prediction successful
- `400`: Bad request (invalid file, no file, etc.)
- `500`: Server error
- `503`: Models not available

---

### 5. Batch Predictions
Upload and predict multiple retinal images at once.

**Endpoint**: `POST /api/batch-predict`

**Headers**:
```
Content-Type: multipart/form-data
```

**Body Parameters**:
- `files` (required): Multiple retinal fundus image files

**Example Request**:
```bash
curl -X POST -F "files=@image1.jpg" -F "files=@image2.jpg" \
     http://localhost:5000/api/batch-predict
```

**Response** (200 OK):
```json
{
  "status": "success",
  "total": 2,
  "processed": 2,
  "results": [
    {
      "prediction": 0,
      "class_name": "No DR",
      "confidence": 0.9523,
      "probabilities": {...},
      "severity_level": "No signs of diabetic retinopathy detected",
      "file": "image1.jpg",
      "status": "success"
    },
    {
      "prediction": 2,
      "class_name": "Moderate",
      "confidence": 0.7845,
      "probabilities": {...},
      "severity_level": "Microaneurysms with some hard exudates...",
      "file": "image2.jpg",
      "status": "success"
    }
  ]
}
```

**Status Codes**:
- `200`: Batch processing complete (may have partial failures)
- `400`: Bad request
- `500`: Server error
- `503`: Models not available

---

## Error Handling

### Common Error Codes

| Code | Message | Solution |
|------|---------|----------|
| 400 | No file provided | Include `file` in multipart form data |
| 400 | File type not allowed | Use JPG, PNG, BMP, or TIFF format |
| 413 | File too large | File must be < 16 MB |
| 500 | Internal server error | Check server logs |
| 503 | Models not loaded | Train models first (see TRAINING.md) |

### Error Response Format
```json
{
  "error": "Error message describing what went wrong",
  "status": "error"
}
```

---

## Response Field Descriptions

### Prediction Object

| Field | Type | Description |
|-------|------|-------------|
| `prediction` | int | Class ID (0-4) |
| `class_name` | str | Human-readable class name |
| `confidence` | float | Model confidence (0.0-1.0) |
| `probabilities` | object | Ensemble probabilities for each class |
| `severity_level` | str | Detailed description of severity |
| `ensemble_scores` | object | Individual model predictions |
| `file` | str | Original filename |
| `status` | str | "success" or "error" |

### DR Classes

| ID | Name | Description |
|----|------|-------------|
| 0 | No DR | No signs of diabetic retinopathy |
| 1 | Mild | Microaneurysms only |
| 2 | Moderate | Microaneurysms with hard exudates and retinal hemorrhages |
| 3 | Severe | Extensive hemorrhages, microaneurysms, and venous beading |
| 4 | Proliferative | Neovascularization or vitreous hemorrhage |

---

## Client Examples

### Python
```python
import requests

# Single prediction
with open('image.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:5000/api/predict', files=files)
    result = response.json()
    print(f"Prediction: {result['class_name']}")
    print(f"Confidence: {result['confidence']:.2%}")
```

### JavaScript/React
```javascript
const formData = new FormData();
formData.append('file', imageFile);

const response = await fetch('http://localhost:5000/api/predict', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(`Prediction: ${result.class_name}`);
console.log(`Confidence: ${(result.confidence * 100).toFixed(2)}%`);
```

### curl
```bash
# Single prediction
curl -X POST -F "file=@retinal_image.jpg" \
     http://localhost:5000/api/predict

# Batch prediction
curl -X POST \
     -F "files=@image1.jpg" \
     -F "files=@image2.jpg" \
     -F "files=@image3.jpg" \
     http://localhost:5000/api/batch-predict
```

### JavaScript (Fetch)
```javascript
// Single image prediction
async function predictDR(imageFile) {
  const formData = new FormData();
  formData.append('file', imageFile);
  
  try {
    const response = await fetch('http://localhost:5000/api/predict', {
      method: 'POST',
      body: formData
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Prediction error:', error);
    throw error;
  }
}

// Usage
const file = document.getElementById('imageInput').files[0];
predictDR(file).then(result => {
  console.log(`DR Stage: ${result.class_name}`);
  console.log(`Confidence: ${(result.confidence * 100).toFixed(2)}%`);
});
```

---

## Rate Limiting

Currently no rate limiting implemented. For production deployment, consider adding:
- Requests per minute per IP
- Authentication tokens
- Request queuing

---

## CORS

The API accepts requests from:
- `http://localhost:3000` (development)
- `http://localhost:5000` (same-origin)

For production, restrict CORS in backend/app.py:
```python
CORS(app, resources={r"/api/*": {"origins": ["https://yourdomain.com"]}})
```

---

## Versioning

Current API Version: **1.0.0**

Endpoint format: `/api/v1/predict` (for future compatibility)

---

## Documentation Generated
**Date**: March 2026  
**API Version**: 1.0.0  
**Last Updated**: March 2026
