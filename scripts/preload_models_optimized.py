#!/usr/bin/env python3
"""
Model preloading script for performance optimization.
Run this script to download and cache all required models before starting the Flask app.
"""

import os
import sys
import time
from utils.model_cache import preload_all_models

def main():
    print("🚀 Starting model preloading for Aadhaar verification system...")
    print("=" * 60)
    
    start_time = time.time()
    
    try:
        # Preload all models
        success = preload_all_models()
        
        if success:
            end_time = time.time()
            duration = end_time - start_time
            
            print("=" * 60)
            print(f"✅ Model preloading completed successfully!")
            print(f"⏱️  Total time: {duration:.2f} seconds")
            print("🎯 Your Flask app will now start much faster!")
            print("\nTo start the optimized Flask app, run:")
            print("   python app.py")
            
        else:
            print("❌ Model preloading failed!")
            print("Please check your internet connection and try again.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️  Model preloading interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error during model preloading: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
