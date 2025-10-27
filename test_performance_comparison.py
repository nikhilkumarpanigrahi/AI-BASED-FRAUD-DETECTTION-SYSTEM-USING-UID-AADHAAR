#!/usr/bin/env python3
"""
Performance comparison script for different Aadhaar fraud detection implementations.
Tests speed and accuracy of various optimized versions.
"""

import os
import time
import sys
import cv2
import numpy as np
from datetime import datetime

def test_ocr_performance():
    """Test OCR performance with different implementations."""
    print("🧪 Testing OCR Performance...")
    print("=" * 50)
    
    # Test images directory
    test_images_dir = "static/uploads"
    if not os.path.exists(test_images_dir):
        print(f"❌ Test images directory not found: {test_images_dir}")
        return
    
    # Get test images
    test_images = [f for f in os.listdir(test_images_dir) 
                  if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
    
    if not test_images:
        print("❌ No test images found in uploads directory")
        return
    
    print(f"📁 Found {len(test_images)} test images")
    
    # Test different implementations
    implementations = [
        ("Original OCR", "utils.ocr_extractor", "extract_aadhaar_data"),
        ("Fast OCR", "utils.ocr_fast", "extract_aadhaar_data_fast"),
        ("Ultra Fast OCR", "utils.ocr_ultra_fast", "extract_aadhaar_ultra_fast")
    ]
    
    results = {}
    
    for name, module_name, function_name in implementations:
        print(f"\n🔍 Testing {name}...")
        try:
            # Import module
            module = __import__(module_name, fromlist=[function_name])
            extract_func = getattr(module, function_name)
            
            total_time = 0
            successful_extractions = 0
            aadhaar_found = 0
            
            for i, image_file in enumerate(test_images[:3]):  # Test first 3 images
                image_path = os.path.join(test_images_dir, image_file)
                
                start_time = time.time()
                try:
                    result = extract_func(image_path)
                    end_time = time.time()
                    
                    processing_time = end_time - start_time
                    total_time += processing_time
                    successful_extractions += 1
                    
                    if result.get('aadhaar_number'):
                        aadhaar_found += 1
                    
                    print(f"  📸 {image_file}: {processing_time:.2f}s - Aadhaar: {'✅' if result.get('aadhaar_number') else '❌'}")
                    
                except Exception as e:
                    print(f"  ❌ {image_file}: Error - {str(e)}")
            
            avg_time = total_time / max(successful_extractions, 1)
            results[name] = {
                'avg_time': avg_time,
                'successful': successful_extractions,
                'aadhaar_found': aadhaar_found,
                'total_images': len(test_images[:3])
            }
            
            print(f"  📊 Average time: {avg_time:.2f}s")
            print(f"  ✅ Success rate: {successful_extractions}/{len(test_images[:3])}")
            print(f"  🔢 Aadhaar found: {aadhaar_found}/{successful_extractions}")
            
        except Exception as e:
            print(f"  ❌ Failed to test {name}: {str(e)}")
    
    # Print comparison
    print("\n" + "=" * 50)
    print("📊 PERFORMANCE COMPARISON")
    print("=" * 50)
    
    for name, stats in results.items():
        print(f"{name:20} | {stats['avg_time']:6.2f}s | {stats['successful']:2}/{stats['total_images']} | {stats['aadhaar_found']:2} Aadhaar")
    
    # Find fastest
    if results:
        fastest = min(results.items(), key=lambda x: x[1]['avg_time'])
        print(f"\n🏆 Fastest: {fastest[0]} ({fastest[1]['avg_time']:.2f}s)")

def test_validation_performance():
    """Test Aadhaar validation performance."""
    print("\n🔍 Testing Aadhaar Validation Performance...")
    print("=" * 50)
    
    # Test different validation implementations
    try:
        from utils.fraud_check import is_valid_aadhaar as original_validate
        from utils.ocr_ultra_fast import validate_aadhaar_ultra_fast as ultra_fast_validate
        
        # Test Aadhaar numbers
        test_numbers = [
            "234567890123",  # Valid
            "123456789012",  # Invalid (starts with 1)
            "234567890124",  # Invalid checksum
            "23456789012",   # Invalid length
            "2345678901234", # Invalid length
            "234567890123",  # Valid (duplicate for cache test)
        ]
        
        print("Testing Original Validation:")
        start_time = time.time()
        for num in test_numbers:
            is_valid, reason = original_validate(num, return_reason=True)
            print(f"  {num}: {'✅' if is_valid else '❌'} - {reason}")
        original_time = time.time() - start_time
        
        print(f"\nOriginal validation time: {original_time:.4f}s")
        
        print("\nTesting Ultra Fast Validation:")
        start_time = time.time()
        for num in test_numbers:
            is_valid, reason = ultra_fast_validate(num)
            print(f"  {num}: {'✅' if is_valid else '❌'} - {reason}")
        ultra_fast_time = time.time() - start_time
        
        print(f"\nUltra fast validation time: {ultra_fast_time:.4f}s")
        print(f"Speed improvement: {original_time/ultra_fast_time:.1f}x faster")
        
    except Exception as e:
        print(f"❌ Validation test failed: {e}")

def create_test_image():
    """Create a test Aadhaar image for testing."""
    print("\n🖼️  Creating test Aadhaar image...")
    
    # Create a simple test image with Aadhaar-like text
    img = np.ones((400, 600, 3), dtype=np.uint8) * 255
    
    # Add some text-like patterns
    cv2.putText(img, "GOVERNMENT OF INDIA", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    cv2.putText(img, "Name: John Doe", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    cv2.putText(img, "DOB: 15/06/1990", (50, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    cv2.putText(img, "2345 6789 0123", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    cv2.putText(img, "Aadhaar Card", (50, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    
    # Save test image
    test_path = "static/uploads/test_aadhaar.png"
    os.makedirs("static/uploads", exist_ok=True)
    cv2.imwrite(test_path, img)
    print(f"✅ Test image created: {test_path}")

def main():
    """Main performance testing function."""
    print("🚀 AADHAAR FRAUD DETECTION - PERFORMANCE TEST")
    print("=" * 60)
    print(f"⏰ Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create test image if needed
    if not os.path.exists("static/uploads") or not os.listdir("static/uploads"):
        create_test_image()
    
    # Run performance tests
    test_ocr_performance()
    test_validation_performance()
    
    print("\n" + "=" * 60)
    print("✅ Performance testing completed!")
    print("💡 Use the lightning fast version for best performance:")
    print("   python start_lightning_fast.py")

if __name__ == '__main__':
    main()
