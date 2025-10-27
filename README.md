# AI-Based Aadhaar Fraud Detection System

An intelligent fraud detection system for Aadhaar cards using AI, OCR, and computer vision techniques.

## 🚀 Features

- **Smart Detection**: Uses YOLOv8 model to detect Aadhaar card regions
- **OCR Extraction**: Advanced OCR to extract information from Aadhaar cards
- **Fraud Detection**: Multiple validation checks to detect potential forgery
- **Fast Processing**: Multiple optimized versions for different performance needs
- **Web Interface**: Beautiful and intuitive web interface
- **Production Ready**: WSGI-ready deployment scripts

## 📋 Prerequisites

- Python 3.8 or higher
- Tesseract OCR installed on your system
- Windows, Linux, or macOS

## 🛠️ Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd ai-based-fraud-detection-system
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
# On Windows
.\venv\Scripts\Activate.ps1

# On Linux/Mac
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Install Tesseract OCR:
- **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
- **Linux**: `sudo apt-get install tesseract-ocr`
- **Mac**: `brew install tesseract`

## 🚦 Quick Start

### Development Mode
```bash
python app.py
```

### Production Mode (Windows)
```bash
python start_production_windows.py
```

### Production Mode (Linux/Mac)
```bash
python start_production.py
```

The application will be available at `http://127.0.0.1:5000`

## 📁 Project Structure

```
ai-based-fraud-detection-system/
├── app.py                          # Main Flask application
├── app_fast.py                     # Fast version
├── app_lightning_fast.py          # Lightning fast version
├── app_ultra_fast.py              # Ultra fast version
├── requirements.txt               # Python dependencies
├── utils/                         # Utility modules
│   ├── detector.py               # Aadhaar card detection
│   ├── ocr_extractor.py          # OCR text extraction
│   ├── fraud_check.py            # Fraud detection logic
│   └── model_cache.py            # Model caching
├── templates/                     # HTML templates
├── static/                        # Static files
│   ├── uploads/                  # Uploaded images
│   └── results/                  # Processed results
├── models/                        # AI models
└── scripts/                       # Utility scripts
```

## 📖 Documentation

- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Detailed setup instructions
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Production deployment guide
- [OPTIMIZATION_GUIDE.md](OPTIMIZATION_GUIDE.md) - Performance optimization
- [QUICK_START_PRODUCTION.md](QUICK_START_PRODUCTION.md) - Quick production start

## 🔧 Configuration

Configure the application by setting environment variables:

```bash
export HOST=127.0.0.1
export PORT=5000
export THREADS=4
```

## 🎯 Usage

1. Navigate to the application URL in your browser
2. Upload an Aadhaar card image
3. Wait for processing to complete
4. View the results and fraud detection analysis

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License.

## ⚠️ Disclaimer

This system is for educational purposes only. Always verify Aadhaar cards through official UIDAI channels for production use.

