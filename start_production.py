#!/usr/bin/env python3
"""
Production startup script for AI-based Fraud Detection System.
This script optimizes the startup process and handles common issues.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_requirements():
    """Check if all requirements are met."""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    
    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: Virtual environment not detected. Consider using a virtual environment.")
    
    # Check Tesseract installation
    try:
        import pytesseract
        tesseract_path = pytesseract.get_tesseract_cmd()
        if not os.path.exists(tesseract_path):
            print("❌ Tesseract OCR not found")
            return False
        print("✅ Tesseract OCR found")
    except Exception as e:
        print(f"❌ Tesseract OCR error: {e}")
        return False
    
    # Check required Python packages
    required_packages = [
        'flask', 'ultralytics', 'opencv-python', 'pillow', 
        'pytesseract', 'easyocr', 'numpy', 'huggingface-hub', 'scikit-image'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("✅ All requirements met")
    return True

def preload_models():
    """Preload models for better performance."""
    print("🔄 Preloading AI models...")
    try:
        from utils.model_cache import preload_all_models
        success = preload_all_models()
        if success:
            print("✅ Models preloaded successfully")
            return True
        else:
            print("⚠️  Model preloading failed, but app will still work")
            return False
    except Exception as e:
        print(f"⚠️  Model preloading error: {e}")
        return False

def create_directories():
    """Create necessary directories."""
    print("📁 Creating directories...")
    directories = ['static/uploads', 'static/results', 'models']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ Directories created")

def start_app():
    """Start the Flask application."""
    print("🚀 Starting AI-based Fraud Detection System...")
    print("=" * 60)
    print("📱 Application will be available at: http://127.0.0.1:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        from app import app
        app.run(debug=False, host='127.0.0.1', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        return False
    
    return True

def main():
    """Main startup function."""
    print("🤖 AI-based Fraud Detection System")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed. Please fix the issues above.")
        return 1
    
    # Create directories
    create_directories()
    
    # Preload models (optional, but recommended)
    print("\n" + "=" * 40)
    preload_models()
    
    # Start the application
    print("\n" + "=" * 40)
    if not start_app():
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

