#!/usr/bin/env python3
"""
Performance testing script for the optimized Aadhaar verification system.
This script measures the performance improvements after optimization.
"""

import os
import sys
import time
import cv2
import numpy as np
from utils.detector import detect_aadhaar_regions
from utils.ocr_extractor import extract_aadhaar_data
from utils.fraud_check import detect_forgery
from utils.model_cache import preload_all_models

def create_test_image():
    """Create a synthetic test Aadhaar image for testing."""
    test_path = os.path.join('static', 'uploads', 'test_aadhaar.jpg')
    os.makedirs(os.path.dirname(test_path), exist_ok=True)
    
    # Create a synthetic Aadhaar-like image
    img = 255 * np.ones((600, 800, 3), dtype=np.uint8)
    
    # Add some text that looks like an Aadhaar card
    cv2.putText(img, 'Government of India', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 2)
    cv2.putText(img, 'Name: John Doe Kumar', (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,0), 2)
    cv2.putText(img, 'DOB: 15/03/1990', (50, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,0), 2)
    cv2.putText(img, '1234 5678 9012', (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 2)
    cv2.putText(img, 'Male', (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,0), 2)
    cv2.putText(img, 'Address: 123 Main Street, City', (50, 280), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,0), 1)
    
    cv2.imwrite(test_path, img)
    return test_path

def test_performance():
    """Test the performance of the verification system."""
    print("🧪 Testing Aadhaar verification performance...")
    print("=" * 60)
    
    # Create test image
    test_image = create_test_image()
    print(f"📷 Created test image: {test_image}")
    
    # Test 1: Model loading time
    print("\n1️⃣ Testing model loading time...")
    start_time = time.time()
    preload_all_models()
    model_load_time = time.time() - start_time
    print(f"   ⏱️  Model loading time: {model_load_time:.2f} seconds")
    
    # Test 2: OCR extraction time
    print("\n2️⃣ Testing OCR extraction time...")
    start_time = time.time()
    parsed_data = extract_aadhaar_data(test_image)
    ocr_time = time.time() - start_time
    print(f"   ⏱️  OCR extraction time: {ocr_time:.2f} seconds")
    print(f"   📄 Extracted data: {parsed_data}")
    
    # Test 3: Fraud detection time
    print("\n3️⃣ Testing fraud detection time...")
    start_time = time.time()
    issues = detect_forgery(parsed_data)
    fraud_time = time.time() - start_time
    print(f"   ⏱️  Fraud detection time: {fraud_time:.2f} seconds")
    print(f"   🔍 Issues found: {issues}")
    
    # Test 4: Total processing time
    total_time = model_load_time + ocr_time + fraud_time
    print(f"\n📊 Total processing time: {total_time:.2f} seconds")
    
    # Performance analysis
    print("\n📈 Performance Analysis:")
    print("=" * 60)
    
    if total_time < 5:
        print("🚀 EXCELLENT: Processing time under 5 seconds!")
    elif total_time < 10:
        print("✅ GOOD: Processing time under 10 seconds!")
    elif total_time < 20:
        print("⚠️  FAIR: Processing time under 20 seconds")
    else:
        print("❌ SLOW: Processing time over 20 seconds")
    
    # Breakdown
    print(f"\n📋 Time Breakdown:")
    print(f"   Model Loading: {model_load_time:.2f}s ({model_load_time/total_time*100:.1f}%)")
    print(f"   OCR Extraction: {ocr_time:.2f}s ({ocr_time/total_time*100:.1f}%)")
    print(f"   Fraud Detection: {fraud_time:.2f}s ({fraud_time/total_time*100:.1f}%)")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    if model_load_time > 2:
        print("   - Consider preloading models at startup")
    if ocr_time > 5:
        print("   - Enable GPU acceleration for OCR")
        print("   - Optimize image preprocessing")
    if fraud_time > 1:
        print("   - Optimize fraud detection algorithms")
    
    # Cleanup
    if os.path.exists(test_image):
        os.remove(test_image)
        print(f"\n🧹 Cleaned up test image")

def main():
    print("🔬 Aadhaar Verification Performance Test")
    print("=" * 60)
    
    try:
        test_performance()
        print("\n✅ Performance test completed successfully!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Performance test interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during performance test: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
