#!/usr/bin/env python3
"""
Test the unified browser backend API
"""

import sys
import time
import requests
import threading
import subprocess
from pathlib import Path

def start_test_backend():
    """Start backend for testing"""
    python_exe = Path("venv/Scripts/python.exe")
    if not python_exe.exists():
        python_exe = sys.executable
    
    cmd = [str(python_exe), "backend/server.py"]
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )
    
    return process

def test_backend_apis():
    """Test all backend API endpoints"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Unified Browser Backend APIs")
    print("=" * 50)
    
    # Test 1: Health check
    print("1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
            data = response.json()
            print(f"   Status: {data.get('status')}")
            print(f"   Backend Ready: {data.get('backend_ready')}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")
    
    # Test 2: Navigation
    print("\n2. Testing navigation...")
    try:
        response = requests.post(f"{base_url}/api/navigate", 
                               json={"url": "https://httpbin.org/html"}, 
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Navigation test passed")
                print(f"   URL: {data.get('url')}")
                print(f"   Title: {data.get('title', 'No title')}")
                print(f"   Has Screenshot: {'screenshot' in data}")
            else:
                print(f"❌ Navigation failed: {data.get('error')}")
        else:
            print(f"❌ Navigation request failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Navigation error: {e}")
    
    # Test 3: Screenshot
    print("\n3. Testing screenshot...")
    try:
        response = requests.get(f"{base_url}/api/screenshot", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Screenshot test passed")
                screenshot_data = data.get('screenshot', '')
                print(f"   Screenshot size: {len(screenshot_data)} characters")
            else:
                print(f"❌ Screenshot failed: {data.get('error')}")
        else:
            print(f"❌ Screenshot request failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Screenshot error: {e}")
    
    # Test 4: Page info
    print("\n4. Testing page info...")
    try:
        response = requests.get(f"{base_url}/api/page-info", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Page info test passed")
                print(f"   Current URL: {data.get('url', 'Unknown')}")
                print(f"   Title: {data.get('title', 'Unknown')}")
            else:
                print(f"❌ Page info failed: {data.get('error')}")
        else:
            print(f"❌ Page info request failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Page info error: {e}")
    
    print("\n🎯 Backend API testing completed!")

def main():
    """Main test function"""
    print("🌐 Unified Browser Backend Test")
    print("=" * 40)
    
    # Start backend
    print("🚀 Starting backend for testing...")
    backend_process = start_test_backend()
    
    # Wait for backend to start
    print("⏳ Waiting for backend to be ready...")
    for i in range(15):  # Wait up to 15 seconds
        try:
            response = requests.get("http://localhost:5000/api/health", timeout=2)
            if response.status_code == 200:
                print("✅ Backend is ready!")
                break
        except:
            pass
        time.sleep(1)
    else:
        print("❌ Backend failed to start")
        backend_process.terminate()
        return 1
    
    try:
        # Run tests
        test_backend_apis()
        
    finally:
        # Cleanup
        print("\n🛑 Shutting down backend...")
        backend_process.terminate()
        backend_process.wait()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())