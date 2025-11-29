#!/usr/bin/env python
"""
Quick start script to launch the referral management system
Runs both Streamlit app and FastAPI server (optional)
"""

import os
import sys
import subprocess
import time
from pathlib import Path

# Set project root
PROJECT_ROOT = Path(__file__).parent
os.chdir(PROJECT_ROOT)

def check_dependencies():
    """Check if required packages are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'streamlit',
        'fastapi',
        'uvicorn',
        'pytesseract',
        'groq',
        'opencv-python',
        'pillow',
        'plotly'
    ]
    
    missing = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"❌ Missing packages: {', '.join(missing)}")
        print("\n📦 Installing missing packages...")
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing, check=True)
        print("✅ Dependencies installed!")
    else:
        print("✅ All dependencies installed!")


def run_migrations():
    """Run database migrations"""
    print("\n🔄 Running database migrations...")
    try:
        from app.utils.migrations import run_migrations
        run_migrations()
        print("✅ Migrations complete!")
    except Exception as e:
        print(f"⚠️ Migration warning: {e}")


def start_streamlit():
    """Start Streamlit app"""
    print("\n🚀 Starting Streamlit app...")
    print("📍 URL: http://localhost:8501")
    print("Press Ctrl+C to stop")
    print("-" * 60)
    
    subprocess.run([
        sys.executable, '-m', 'streamlit', 'run',
        'app/main.py',
        '--server.port=8501',
        '--server.headless=true'
    ])


def start_fastapi():
    """Start FastAPI server (optional)"""
    print("\n🌐 Starting FastAPI server...")
    print("📍 API URL: http://localhost:8000")
    print("📍 Docs: http://localhost:8000/docs")
    print("-" * 60)
    
    subprocess.run([
        sys.executable, '-m', 'uvicorn',
        'app.api:app',
        '--host', '0.0.0.0',
        '--port', '8000',
        '--reload'
    ])


def main():
    """Main entry point"""
    
    print("=" * 60)
    print("🏥 PATIENT REFERRAL MANAGEMENT SYSTEM")
    print("=" * 60)
    
    # Check dependencies
    check_dependencies()
    
    # Run migrations
    run_migrations()
    
    print("\n" + "=" * 60)
    print("LAUNCH OPTIONS")
    print("=" * 60)
    print("1. Streamlit App Only (Recommended)")
    print("2. Streamlit + FastAPI (Full Stack)")
    print("3. FastAPI Only")
    print("4. Run Tests")
    print("5. Exit")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == '1':
        start_streamlit()
    
    elif choice == '2':
        print("\n⚠️ This will start both servers.")
        print("Streamlit: http://localhost:8501")
        print("FastAPI:   http://localhost:8000")
        print("\nStarting in separate terminals...")
        
        # Start FastAPI in background
        import threading
        api_thread = threading.Thread(target=start_fastapi, daemon=True)
        api_thread.start()
        
        time.sleep(2)
        
        # Start Streamlit in foreground
        start_streamlit()
    
    elif choice == '3':
        start_fastapi()
    
    elif choice == '4':
        print("\n🧪 Running tests...")
        subprocess.run([sys.executable, 'test_workflow.py'])
    
    elif choice == '5':
        print("\n👋 Goodbye!")
        sys.exit(0)
    
    else:
        print("\n❌ Invalid choice. Exiting.")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✋ Stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
