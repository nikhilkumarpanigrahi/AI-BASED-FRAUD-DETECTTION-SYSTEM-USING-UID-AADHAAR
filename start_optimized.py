#!/usr/bin/env python3
"""
Optimized startup script for the Aadhaar verification system.
This script preloads models and starts the Flask app with optimizations.
"""

import os
import sys
import time
import subprocess
from utils.model_cache import preload_all_models

def main():
    print("🚀 Starting Optimized Aadhaar Verification System")
    print("=" * 60)
    
    # Check if models are already preloaded
    models_dir = os.path.join(os.getcwd(), "models")
    model_path = os.path.join(models_dir, "model.pt")
    
    if not os.path.exists(model_path):
        print("📥 Models not found. Preloading models...")
        print("   This may take a few minutes on first run...")
        
        start_time = time.time()
        success = preload_all_models()
        end_time = time.time()
        
        if success:
            print(f"✅ Models preloaded successfully in {end_time - start_time:.2f} seconds!")
        else:
            print("❌ Failed to preload models!")
            print("Please check your internet connection and try again.")
            sys.exit(1)
    else:
        print("✅ Models already preloaded!")
    
    print("\n🎯 Starting Flask application with optimizations...")
    print("   - Model caching enabled")
    print("   - GPU acceleration enabled")
    print("   - Async processing enabled")
    print("   - Image optimization enabled")
    print("\n🌐 Server will be available at: http://localhost:5000")
    print("=" * 60)
    
    # Start the Flask app
    try:
        subprocess.run([sys.executable, "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user.")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
