#!/usr/bin/env python3
"""
Lightning Fast Aadhaar Fraud Detection System
Preloads models for maximum performance
"""

import os
import sys
import time
from utils.ocr_ultra_fast import get_ultra_fast_ocr_reader

def preload_models():
    """Preload all models for maximum performance."""
    print("🚀 Preloading models for lightning-fast performance...")
    
    start_time = time.time()
    
    try:
        # Preload OCR reader
        print("📖 Loading OCR reader...")
        ocr_reader = get_ultra_fast_ocr_reader()
        print("✅ OCR reader loaded successfully!")
        
        # Test OCR with a small operation to warm up
        print("🔥 Warming up OCR engine...")
        import numpy as np
        test_img = np.ones((100, 100, 3), dtype=np.uint8) * 255
        try:
            ocr_reader.readtext(test_img, detail=0)
            print("✅ OCR engine warmed up!")
        except:
            print("⚠️  OCR warmup failed, but reader is ready")
        
        load_time = time.time() - start_time
        print(f"⚡ All models loaded in {load_time:.2f} seconds!")
        print("🚀 System ready for lightning-fast processing!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error preloading models: {e}")
        return False

def main():
    """Main startup function."""
    print("=" * 60)
    print("🔥 LIGHTNING FAST AADHAAR FRAUD DETECTION SYSTEM 🔥")
    print("=" * 60)
    
    # Preload models
    if not preload_models():
        print("❌ Failed to preload models. Exiting...")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🚀 Starting Lightning Fast Server...")
    print("⚡ Processing time: 1-2 seconds per image")
    print("🌐 Server will be available at: http://127.0.0.1:5000")
    print("=" * 60)
    
    # Import and run the app
    from app_lightning_fast import app
    app.run(debug=False, host='127.0.0.1', port=5000, threaded=True)

if __name__ == '__main__':
    main()
