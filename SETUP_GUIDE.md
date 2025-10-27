# AI-based Fraud Detection System - Setup Guide

## 🎯 Overview
This system uses AI/ML models to detect fraudulent Aadhaar cards by analyzing OCR-extracted text and validating various fields.

## 📋 Prerequisites

### System Requirements
- **Operating System**: Windows 10/11 (tested), Linux/macOS (compatible)
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB (8GB+ recommended for better performance)
- **Storage**: At least 2GB free space for models and dependencies

### Required Software
1. **Python 3.8+** - Download from [python.org](https://python.org)
2. **Tesseract OCR** - Download from [GitHub UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
3. **Git** (optional) - For cloning the repository

## 🚀 Quick Start

### Method 1: Using the Production Script (Recommended)
```bash
# 1. Navigate to project directory
cd "C:\Users\bharg\ai based fraud detection system"

# 2. Activate virtual environment (if using one)
venv\Scripts\activate

# 3. Run the production startup script
python start_production.py
```

### Method 2: Manual Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the application
python app.py
```

## 🔧 Detailed Setup Instructions

### Step 1: Install Tesseract OCR
1. Download Tesseract installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer with default settings
3. Add Tesseract to your PATH environment variable:
   - Add `C:\Program Files\Tesseract-OCR` to your PATH
   - Or the script will auto-detect common installation paths

### Step 2: Set Up Python Environment
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Verify Installation
```bash
# Test Tesseract installation
python scripts/check_tesseract.py

# Test model loading
python -c "from utils.model_cache import preload_all_models; preload_all_models()"

# Test OCR functionality
python -c "from utils.ocr_extractor import extract_aadhaar_data; print(extract_aadhaar_data('static/uploads/sample_aadhaar.jpg'))"
```

## 🎮 Usage

### Starting the Application
1. **Production Mode** (Recommended):
   ```bash
   python start_production.py
   ```

2. **Development Mode**:
   ```bash
   python app.py
   ```

3. **Access the Web Interface**:
   - Open your browser
   - Navigate to: `http://127.0.0.1:5000`
   - Upload an Aadhaar card image
   - View the fraud detection results

### Supported Image Formats
- **Formats**: JPG, JPEG, PNG, WEBP
- **Size**: Recommended 1200x1200 pixels or smaller
- **Types**: Both physical Aadhaar cards and e-Aadhaar PDFs (converted to images)

## 🔍 Troubleshooting

### Common Issues and Solutions

#### 1. Tesseract OCR Not Found
**Error**: `Tesseract OCR is not installed!`
**Solution**:
- Download and install Tesseract from the official website
- Ensure it's added to your PATH environment variable
- Run `python scripts/check_tesseract.py` to verify

#### 2. Missing Python Dependencies
**Error**: `ModuleNotFoundError: No module named 'xxx'`
**Solution**:
```bash
pip install -r requirements.txt
```

#### 3. Model Download Issues
**Error**: `Error downloading YOLO model`
**Solution**:
- Check internet connection
- Ensure you have sufficient disk space
- Try running: `python -c "from utils.model_cache import preload_all_models; preload_all_models()"`

#### 4. GPU/CUDA Issues
**Warning**: `Neither CUDA nor MPS are available - defaulting to CPU`
**Note**: This is normal if you don't have a CUDA-compatible GPU. The system will work on CPU, just slower.

#### 5. Flask Port Already in Use
**Error**: `Address already in use`
**Solution**:
- Kill the existing process: `taskkill /f /im python.exe` (Windows)
- Or change the port in `app.py`: `app.run(port=5001)`

#### 6. Permission Issues
**Error**: `Permission denied`
**Solution**:
- Run as administrator (Windows)
- Check file/folder permissions
- Ensure the uploads directory is writable

### Performance Optimization

#### For Better Performance:
1. **Use GPU**: Install CUDA-compatible PyTorch for faster processing
2. **Preload Models**: Use `start_production.py` which preloads models
3. **Optimize Images**: Use images with good contrast and resolution
4. **Close Other Applications**: Free up RAM for better performance

#### For Development:
1. **Use Virtual Environment**: Isolate dependencies
2. **Enable Debug Mode**: Set `debug=True` in `app.py` for development
3. **Monitor Logs**: Check console output for errors

## 📁 Project Structure
```
ai-based-fraud-detection-system/
├── app.py                 # Main Flask application
├── start_production.py    # Production startup script
├── requirements.txt       # Python dependencies
├── models/               # AI model storage
├── static/
│   ├── uploads/          # Uploaded images
│   └── results/          # Processing results
├── templates/            # HTML templates
├── utils/                # Utility modules
│   ├── detector.py        # YOLO detection
│   ├── ocr_extractor.py  # OCR processing
│   ├── fraud_check.py    # Fraud detection
│   └── model_cache.py    # Model management
└── scripts/              # Utility scripts
```

## 🔒 Security Notes
- This is a development/demo system
- Do not use in production without proper security measures
- Consider adding authentication and input validation
- Be cautious with sensitive data processing

## 📞 Support
If you encounter issues:
1. Check this troubleshooting guide
2. Verify all prerequisites are installed
3. Check the console output for specific error messages
4. Ensure you're using the correct Python version and virtual environment

## 🎉 Success Indicators
Your setup is working correctly if:
- ✅ Tesseract OCR is detected
- ✅ All Python packages are installed
- ✅ Models download and load successfully
- ✅ Flask application starts without errors
- ✅ Web interface is accessible at http://127.0.0.1:5000
- ✅ OCR extraction works with sample images

