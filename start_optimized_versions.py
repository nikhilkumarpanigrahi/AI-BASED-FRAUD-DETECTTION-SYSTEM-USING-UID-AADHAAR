#!/usr/bin/env python3
"""
Startup script for different optimized versions of the Aadhaar fraud detection system.
Choose the version that best fits your performance needs.
"""

import os
import sys
import time
import subprocess

def print_banner():
    """Print startup banner."""
    print("=" * 70)
    print("🔥 AADHAAR FRAUD DETECTION SYSTEM - OPTIMIZED VERSIONS 🔥")
    print("=" * 70)
    print("Choose your preferred performance level:")
    print()

def show_menu():
    """Show version selection menu."""
    print("1. 🐌 ORIGINAL VERSION")
    print("   - Full features, slower processing (10-15 seconds)")
    print("   - Best accuracy, comprehensive validation")
    print("   - File: app.py")
    print()
    
    print("2. ⚡ FAST VERSION")
    print("   - Optimized processing (5-8 seconds)")
    print("   - Good accuracy, faster validation")
    print("   - File: app_fast.py")
    print()
    
    print("3. 🚀 ULTRA FAST VERSION")
    print("   - High-speed processing (3-5 seconds)")
    print("   - Balanced speed and accuracy")
    print("   - File: app_ultra_fast.py")
    print()
    
    print("4. ⚡ LIGHTNING FAST VERSION (RECOMMENDED)")
    print("   - Maximum speed (1-2 seconds)")
    print("   - Optimized for production use")
    print("   - File: app_lightning_fast.py")
    print()
    
    print("5. 🧪 PERFORMANCE TEST")
    print("   - Test all versions and compare performance")
    print("   - File: test_performance_comparison.py")
    print()
    
    print("6. ❌ EXIT")
    print()

def run_version(version):
    """Run the selected version."""
    version_files = {
        '1': 'app.py',
        '2': 'app_fast.py', 
        '3': 'app_ultra_fast.py',
        '4': 'app_lightning_fast.py',
        '5': 'test_performance_comparison.py'
    }
    
    if version not in version_files:
        print("❌ Invalid selection!")
        return False
    
    file_name = version_files[version]
    
    if not os.path.exists(file_name):
        print(f"❌ File not found: {file_name}")
        return False
    
    print(f"🚀 Starting {file_name}...")
    print("=" * 50)
    
    try:
        if version == '5':  # Performance test
            subprocess.run([sys.executable, file_name], check=True)
        else:  # App versions
            subprocess.run([sys.executable, file_name], check=True)
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running {file_name}: {e}")
        return False
    
    return True

def check_dependencies():
    """Check if required dependencies are installed."""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'flask', 'opencv-python', 'easyocr', 'numpy', 
        'pytesseract', 'ultralytics', 'huggingface_hub'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 Install missing packages with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    print("✅ All dependencies are installed!")
    return True

def main():
    """Main function."""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again.")
        return
    
    print()
    
    while True:
        show_menu()
        
        try:
            choice = input("Enter your choice (1-6): ").strip()
            
            if choice == '6':
                print("👋 Goodbye!")
                break
            elif choice in ['1', '2', '3', '4', '5']:
                print()
                if run_version(choice):
                    print("\n✅ Process completed successfully!")
                else:
                    print("\n❌ Process failed!")
                print("\nPress Enter to continue...")
                input()
            else:
                print("❌ Invalid choice! Please enter 1-6.")
                print()
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            print()

if __name__ == '__main__':
    main()
