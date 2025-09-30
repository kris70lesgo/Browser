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

def start_backend():
    """Start the Python backend server"""
    print("🚀 Starting Python backend...")
    
    # Get the correct Python executable
    python_exe = sys.executable
    if "venv" in python_exe or "Scripts" in python_exe:
        # Already in virtual environment
        cmd = [python_exe, "backend/server.py"]
    else:
        # Try to use virtual environment if it exists
        venv_python = Path("venv/Scripts/python.exe")
        if venv_python.exists():
            cmd = [str(venv_python), "backend/server.py"]
        else:
            cmd = [python_exe, "backend/server.py"]
    
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            bufsize=1
        )
        
        # Print backend output
        for line in iter(process.stdout.readline, ''):
            print(f"[Backend] {line.strip()}")
            
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        return None
    
    return process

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
        subprocess.run(["npm", "--version"], check=True, capture_output=True)
        
        # Start Electron
        process = subprocess.Popen(
            ["npm", "start"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        )
        
        return process
        
    except subprocess.CalledProcessError:
        print("❌ npm not found. Please install Node.js")
        return None
    except Exception as e:
        print(f"❌ Failed to start frontend: {e}")
        return None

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
        return 1
    
    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        return 1
    
    print("✅ Both backend and frontend started successfully!")
    print("🎉 Unified Browser is now running")
    print("\nPress Ctrl+C to stop all processes")
    
    try:
        # Wait for frontend to exit
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        if frontend_process:
            frontend_process.terminate()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())