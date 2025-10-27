#!/usr/bin/env python3
"""
Production server startup for Aadhaar Verification System on Windows.
Uses Waitress WSGI server (Windows-compatible alternative to Gunicorn).
"""

import os
import sys

def main():
    print("🚀 Starting Production Aadhaar Verification System (Windows)")
    print("=" * 60)
    
    # Check if waitress is installed
    try:
        from waitress import serve
        print("✅ Waitress found")
    except ImportError:
        print("❌ Waitress not installed!")
        print("Installing Waitress...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "waitress"])
        from waitress import serve
        print("✅ Waitress installed")
    
    # Import the app
    from app import app
    
    # Production configuration
    host = os.getenv('HOST', '127.0.0.1')
    port = int(os.getenv('PORT', '5000'))
    threads = int(os.getenv('THREADS', '4'))
    
    print(f"\n📊 Production Configuration:")
    print(f"   - Host: {host}")
    print(f"   - Port: {port}")
    print(f"   - Threads: {threads}")
    print(f"\n🌐 Server will be available at: http://{host}:{port}")
    print("=" * 60)
    print("\nPress CTRL+C to stop the server\n")
    
    try:
        serve(app, host=host, port=port, threads=threads)
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user.")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

