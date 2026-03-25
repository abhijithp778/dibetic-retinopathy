#!/usr/bin/env python3
"""
Quick Start Script for DR Detection System

This script provides easy setup and testing of the system.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_banner(text):
    """Print colored banner"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def check_python():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. Found: {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor} found")
    return True

def check_node():
    """Check Node.js installation"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        print(f"✅ Node.js {result.stdout.strip()} found")
        return True
    except FileNotFoundError:
        print("❌ Node.js not found. Please install from https://nodejs.org/")
        return False

def setup_backend():
    """Setup backend"""
    print_banner("Setting up Backend")
    
    # Check if venv exists
    venv_path = Path('backend/venv')
    if not venv_path.exists():
        print("Creating virtual environment...")
        subprocess.run([sys.executable, '-m', 'venv', 'backend/venv'], check=True)
    
    # Activate venv and install
    if platform.system() == 'Windows':
        pip_cmd = 'backend\\venv\\Scripts\\pip'
    else:
        pip_cmd = 'backend/venv/bin/pip'
    
    print("Installing dependencies...")
    subprocess.run([pip_cmd, 'install', '-r', 'backend/requirements.txt'], check=True)
    
    print("✅ Backend setup complete")

def setup_frontend():
    """Setup frontend"""
    print_banner("Setting up Frontend")
    
    print("Installing npm dependencies...")
    os.chdir('frontend')
    subprocess.run(['npm', 'install'], check=True)
    os.chdir('..')
    
    print("✅ Frontend setup complete")

def create_demo_data():
    """Create demo data"""
    print_banner("Creating Demo Data")
    
    print("Generating demo retinal images...")
    
    if platform.system() == 'Windows':
        python_cmd = 'backend\\venv\\Scripts\\python'
    else:
        python_cmd = 'backend/venv/bin/python'
    
    subprocess.run([
        python_cmd, '-c',
        'import sys; sys.path.insert(0, "backend"); from models.train import create_demo_data; create_demo_data()'
    ], check=True)
    
    print("✅ Demo data created in backend/demo_data")

def main():
    """Main setup function"""
    print_banner("Diabetic Retinopathy Detection - Quick Start")
    
    print("Checking prerequisites...")
    if not check_python():
        return False
    
    if not check_node():
        print("Would you like to continue anyway? (y/n)")
        if input().lower() != 'y':
            return False
    
    try:
        setup_backend()
        setup_frontend()
        create_demo_data()
        
        print_banner("Setup Complete!")
        print("Next steps:")
        print("1. Terminal 1 - Start Backend:")
        print("   cd backend")
        print("   python app.py")
        print("\n2. Terminal 2 - Start Frontend:")
        print("   cd frontend")
        print("   npm start")
        print("\n3. Open browser to http://localhost:3000")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
