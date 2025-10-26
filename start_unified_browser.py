#!/usr/bin/env python3
"""
Unified Browser Launcher
Starts the Python backend and Electron frontend
"""

import os
import sys
import time
import subprocess
import threading
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def start_backend():
    """Start the Python backend server"""
    print("[Backend] Starting Python backend...")
    
    # Use the virtual environment Python
    venv_python = Path("venv/Scripts/python.exe")
    if venv_python.exists():
        python_exe = str(venv_python)
    else:
        python_exe = sys.executable
    
    try:
        # Start the backend server
        subprocess.run([python_exe, "backend/server.py"], cwd=os.getcwd())
    except Exception as e:
        print(f"[Backend] Error: {e}")

def wait_for_backend(timeout=30):
    """Wait for backend to be ready"""
    print("⏳ Waiting for backend to be ready...")
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get("http://localhost:5000/api/health", timeout=2)
            if response.status_code == 200:
                print("✅ Backend is ready!")
                return True
        except requests.exceptions.RequestException:
            pass
        
        time.sleep(1)
    
    print("❌ Backend failed to start within timeout")
    return False

def start_frontend():
    """Start the Electron frontend"""
    print("🖥️  Starting Electron frontend...")
    
    try:
        # Check if npm is available
        subprocess.run(["npm", "--version"], check=True, capture_output=True, shell=True)
        
        # Start Electron
        subprocess.run(["npm", "start"], cwd=os.getcwd(), shell=True)
        
    except subprocess.CalledProcessError:
        print("❌ npm not found. Please install Node.js from https://nodejs.org/")
        print("💡 After installing Node.js, run 'npm install' in this directory")
        return False
    except Exception as e:
        print(f"❌ Failed to start frontend: {e}")
        print("💡 Make sure Node.js is installed and run 'npm install' first")
        return False
    
    return True

def main():
    """Main launcher function"""
    print("🌐 Unified Browser Launcher")
    print("=" * 40)
    
    # Change to project directory
    os.chdir(Path(__file__).parent)
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait for backend to be ready
    if not wait_for_backend():
        print("❌ Cannot start frontend without backend")
        print("💡 Check if Python backend dependencies are installed:")
        print("   pip install -r backend/requirements.txt")
        return 1
    
    # Start frontend
    if not start_frontend():
        print("❌ Frontend failed to start")
        print("💡 To fix this:")
        print("   1. Install Node.js from https://nodejs.org/")
        print("   2. Run: npm install")
        print("   3. Run: npm start")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())