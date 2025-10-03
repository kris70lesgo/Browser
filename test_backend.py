#!/usr/bin/env python3
"""
Test Backend Only
Quick test to ensure the Python backend works
"""

import subprocess
import sys
import time
import requests
from pathlib import Path

def test_backend():
    """Test the backend server"""
    print("🧪 Testing Backend Server...")
    
    # Use virtual environment python
    venv_python = Path("venv/Scripts/python.exe")
    if venv_python.exists():
        python_exe = str(venv_python)
        print(f"✅ Using virtual environment: {python_exe}")
    else:
        python_exe = sys.executable
        print(f"⚠️  Using system Python: {python_exe}")
    
    print("🚀 Starting backend server...")
    try:
        # Start backend in background
        process = subprocess.Popen([python_exe, "backend/server.py"])
        
        # Wait for startup
        print("⏳ Waiting for server to start...")
        time.sleep(5)
        
        # Test health endpoint
        print("🔍 Testing health endpoint...")
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        
        if response.status_code == 200:
            print("✅ Backend is working!")
            print(f"📄 Response: {response.json()}")
        else:
            print(f"❌ Backend returned status {response.status_code}")
        
        # Test navigation endpoint
        print("🔍 Testing navigation...")
        nav_response = requests.post("http://localhost:5000/api/navigate", 
                                   json={"url": "https://example.com"}, 
                                   timeout=10)
        
        if nav_response.status_code == 200:
            print("✅ Navigation endpoint works!")
            data = nav_response.json()
            if data.get('success'):
                print("✅ Navigation successful!")
            else:
                print(f"⚠️  Navigation error: {data.get('error')}")
        else:
            print(f"❌ Navigation failed with status {nav_response.status_code}")
            
    except Exception as e:
        print(f"❌ Backend test failed: {e}")
    finally:
        # Clean up
        if 'process' in locals():
            process.terminate()
            print("🛑 Backend stopped")

if __name__ == "__main__":
    test_backend()