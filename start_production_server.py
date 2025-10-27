#!/usr/bin/env python3
"""
Production server startup for Aadhaar Verification System.
Uses Gunicorn WSGI server for production deployment.
"""

import os
import sys
import subprocess

def main():
    print("🚀 Starting Production Aadhaar Verification System")
    print("=" * 60)
    
    # Check if Gunicorn is installed
    try:
        import gunicorn
        print("✅ Gunicorn found")
    except ImportError:
        print("❌ Gunicorn not installed!")
        print("Installing Gunicorn...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "gunicorn"])
        print("✅ Gunicorn installed")
    
    # Production configuration
    bind_address = os.getenv('BIND_ADDRESS', '127.0.0.1:5000')
    workers = int(os.getenv('WORKERS', '2'))
    timeout = int(os.getenv('TIMEOUT', '120'))
    log_level = os.getenv('LOG_LEVEL', 'info')
    
    print(f"\n📊 Production Configuration:")
    print(f"   - Address: {bind_address}")
    print(f"   - Workers: {workers}")
    print(f"   - Timeout: {timeout}s")
    print(f"   - Log Level: {log_level}")
    print(f"\n🌐 Server will be available at: http://{bind_address}")
    print("=" * 60)
    print("\nPress CTRL+C to stop the server\n")
    
    try:
        # Start Gunicorn with production settings
        cmd = [
            'gunicorn',
            'wsgi:app',
            '--bind', bind_address,
            '--workers', str(workers),
            '--timeout', str(timeout),
            '--log-level', log_level,
            '--access-logfile', '-',
            '--error-logfile', '-',
            '--capture-output'
        ]
        
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user.")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

