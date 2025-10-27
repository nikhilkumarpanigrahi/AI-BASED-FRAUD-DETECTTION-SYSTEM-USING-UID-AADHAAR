import os
import sys
import subprocess
from pathlib import Path

def check_tesseract():
    try:
        import pytesseract
        path = pytesseract.get_tesseract_cmd()
        if os.path.exists(path):
            print(f"Tesseract is installed at: {path}")
            return True
    except Exception as e:
        pass

    # Common installation paths
    common_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            print(f"Tesseract found at: {path}")
            return True
            
    print("Tesseract OCR is not installed!")
    print("\nPlease install Tesseract OCR:")
    print("1. Download installer from: https://github.com/UB-Mannheim/tesseract/wiki")
    print("2. Run the installer")
    print("3. Add installation directory to PATH")
    return False

if __name__ == "__main__":
    check_tesseract()