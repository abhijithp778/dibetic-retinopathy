#!/usr/bin/env python3
"""
System Test Script

Run this to verify all components are working correctly.
"""

import os
import sys
import requests
import time
from pathlib import Path

def print_header(text):
    """Print test header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def test_backend_running():
    """Test if backend is running"""
    print_header("Testing Backend Connection")
    
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend is running")
            print(f"   Status: {data.get('status')}")
            print(f"   Models ready: {data.get('models_ready')}")
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend (http://localhost:5000)")
        print("   Make sure backend server is running: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error connecting to backend: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print_header("Testing API Endpoints")
    
    endpoints = [
        ('GET', '/api/health', 'Health Check'),
        ('GET', '/api/classes', 'Get Classes'),
        ('GET', '/api/info', 'Get Info'),
    ]
    
    results = []
    for method, endpoint, description in endpoints:
        try:
            response = requests.get(f'http://localhost:5000{endpoint}', timeout=5)
            if response.status_code == 200:
                print(f"✅ {description}")
                results.append(True)
            else:
                print(f"❌ {description} - Status {response.status_code}")
                results.append(False)
        except Exception as e:
            print(f"❌ {description} - {e}")
            results.append(False)
    
    return all(results)

def test_prediction_with_image():
    """Test prediction with a sample image"""
    print_header("Testing Image Prediction")
    
    # Create a simple test image
    try:
        from PIL import Image
        import numpy as np
        
        # Create dummy retinal image
        img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        img = Image.fromarray(img_array)
        
        # Save temporarily
        test_image_path = '/tmp/test_image.jpg' if sys.platform != 'win32' else 'test_image.jpg'
        img.save(test_image_path)
        
        # Test prediction
        with open(test_image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post('http://localhost:5000/api/predict', files=files, timeout=30)
        
        # Clean up
        if os.path.exists(test_image_path):
            os.remove(test_image_path)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Prediction successful")
            print(f"   Predicted class: {result.get('class_name')}")
            print(f"   Confidence: {result.get('confidence', 0):.2%}")
            return True
        else:
            print(f"❌ Prediction failed - Status {response.status_code}")
            error = response.json()
            print(f"   Error: {error.get('error', 'Unknown error')}")
            return False
    
    except ImportError:
        print("⚠️  PIL not available, skipping image test")
        print("   Install with: pip install pillow")
        return None
    except Exception as e:
        print(f"❌ Error during prediction test: {e}")
        return False

def test_frontend_running():
    """Test if frontend is running"""
    print_header("Testing Frontend Connection")
    
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print(f"✅ Frontend is running at http://localhost:3000")
            return True
        else:
            print(f"❌ Frontend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to frontend (http://localhost:3000)")
        print("   Make sure frontend is running: npm start (in frontend directory)")
        return False
    except Exception as e:
        print(f"⚠️  Cannot test frontend: {e}")
        return None

def check_files():
    """Check if required files exist"""
    print_header("Checking Project Structure")
    
    required_files = [
        'backend/app.py',
        'backend/config.py',
        'backend/models/model_loader.py',
        'backend/requirements.txt',
        'frontend/package.json',
        'frontend/src/App.js',
        'README.md',
        'SETUP.md',
        'DATASET_GUIDE.md',
    ]
    
    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - NOT FOUND")
            all_exist = False
    
    return all_exist

def main():
    """Run all tests"""
    print_header("Diabetic Retinopathy Detection System - Test Suite")
    
    print("Running system tests...\n")
    
    # Check files
    files_ok = check_files()
    
    # Test backend
    backend_ok = test_backend_running()
    
    if backend_ok:
        # Test endpoints
        endpoints_ok = test_api_endpoints()
        
        # Test prediction
        prediction_ok = test_prediction_with_image()
    else:
        endpoints_ok = False
        prediction_ok = False
    
    # Test frontend
    frontend_ok = test_frontend_running()
    
    # Summary
    print_header("Test Summary")
    
    print("\n✅ Passed Tests:")
    print(f"  • Project structure: {'OK' if files_ok else 'FAILED'}")
    print(f"  • Backend connection: {'OK' if backend_ok else 'FAILED'}")
    print(f"  • API endpoints: {'OK' if endpoints_ok else 'FAILED'}")
    print(f"  • Image prediction: {'OK' if prediction_ok else 'FAILED'}")
    print(f"  • Frontend: {'OK' if frontend_ok else 'NOT RUNNING or FAILED'}")
    
    print("\n📋 Status:")
    all_ok = files_ok and backend_ok
    if all_ok:
        print("✅ System is ready for testing!")
        print("\nNext steps:")
        print("1. Open http://localhost:3000 in your browser")
        print("2. Upload a retinal image")
        print("3. View the prediction results")
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\nTroubleshooting:")
        if not files_ok:
            print("• Ensure you're running this from the project root directory")
        if not backend_ok:
            print("• Start backend: cd backend && python app.py")
        if not frontend_ok:
            print("• Start frontend: cd frontend && npm start")

if __name__ == '__main__':
    main()
